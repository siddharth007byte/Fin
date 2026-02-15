"""
Risk Profiling Module
Assesses user risk tolerance and investment profile
"""

import pandas as pd
import numpy as np


class RiskProfiler:
    """Assess and manage user risk profiles"""
    
    def __init__(self):
        self.questions = [
            {
                'id': 'age',
                'question': 'What is your age range?',
                'options': {
                    '18-25': 10,
                    '26-35': 9,
                    '36-45': 7,
                    '46-55': 5,
                    '56-65': 3,
                    '65+': 2
                }
            },
            {
                'id': 'investment_horizon',
                'question': 'What is your investment time horizon?',
                'options': {
                    'Less than 1 year': 2,
                    '1-3 years': 4,
                    '3-5 years': 6,
                    '5-10 years': 8,
                    'More than 10 years': 10
                }
            },
            {
                'id': 'experience',
                'question': 'What is your trading experience level?',
                'options': {
                    'Beginner (< 1 year)': 2,
                    'Novice (1-2 years)': 4,
                    'Intermediate (2-5 years)': 6,
                    'Advanced (5-10 years)': 8,
                    'Expert (> 10 years)': 10
                }
            },
            {
                'id': 'risk_reaction',
                'question': 'If your portfolio dropped 20% in a month, you would:',
                'options': {
                    'Sell everything immediately': 1,
                    'Sell some positions': 3,
                    'Hold and wait': 5,
                    'Buy more at lower prices': 8,
                    'Invest significantly more': 10
                }
            },
            {
                'id': 'income_stability',
                'question': 'How stable is your income?',
                'options': {
                    'Very unstable': 2,
                    'Somewhat unstable': 4,
                    'Stable': 6,
                    'Very stable': 8,
                    'Multiple income streams': 10
                }
            },
            {
                'id': 'investment_goal',
                'question': 'What is your primary investment goal?',
                'options': {
                    'Capital preservation': 2,
                    'Income generation': 4,
                    'Balanced growth': 6,
                    'Capital appreciation': 8,
                    'Aggressive growth': 10
                }
            }
        ]
        
    def calculate_risk_score(self, answers):
        """
        Calculate risk score from questionnaire answers
        
        Args:
            answers (dict): User answers to questionnaire
            
        Returns:
            dict: Risk profile with score and category
        """
        total_score = 0
        max_score = 0
        
        for question in self.questions:
            qid = question['id']
            if qid in answers:
                answer = answers[qid]
                total_score += question['options'].get(answer, 0)
            max_score += 10
        
        # Normalize to 0-10 scale
        risk_score = (total_score / max_score) * 10
        
        # Determine risk category
        if risk_score <= 3:
            category = "Conservative"
            description = "Low risk tolerance - Focus on capital preservation"
        elif risk_score <= 5:
            category = "Moderately Conservative"
            description = "Below average risk tolerance - Balanced with safety bias"
        elif risk_score <= 7:
            category = "Moderate"
            description = "Average risk tolerance - Balanced approach"
        elif risk_score <= 8.5:
            category = "Moderately Aggressive"
            description = "Above average risk tolerance - Growth focused"
        else:
            category = "Aggressive"
            description = "High risk tolerance - Maximum growth potential"
        
        return {
            'risk_score': round(risk_score, 2),
            'category': category,
            'description': description,
            'recommended_allocation': self._get_allocation(risk_score)
        }
    
    def _get_allocation(self, risk_score):
        """
        Get recommended asset allocation based on risk score
        
        Args:
            risk_score (float): Risk score 0-10
            
        Returns:
            dict: Recommended allocation percentages
        """
        if risk_score <= 3:
            return {
                'crypto': 10,
                'stocks': 30,
                'bonds': 40,
                'cash': 20
            }
        elif risk_score <= 5:
            return {
                'crypto': 20,
                'stocks': 50,
                'bonds': 20,
                'cash': 10
            }
        elif risk_score <= 7:
            return {
                'crypto': 30,
                'stocks': 60,
                'bonds': 10,
                'cash': 0
            }
        elif risk_score <= 8.5:
            return {
                'crypto': 50,
                'stocks': 45,
                'bonds': 5,
                'cash': 0
            }
        else:
            return {
                'crypto': 70,
                'stocks': 30,
                'bonds': 0,
                'cash': 0
            }
    
    def get_strategy_constraints(self, risk_profile):
        """
        Get trading strategy constraints based on risk profile
        
        Args:
            risk_profile (dict): User risk profile
            
        Returns:
            dict: Strategy constraints
        """
        risk_score = risk_profile['risk_score']
        
        return {
            'max_position_size': min(0.05 + (risk_score / 100), 0.20),  # 5-20%
            'max_leverage': 1 + (risk_score / 10),  # 1x to 2x
            'stop_loss_pct': max(0.02, 0.10 - (risk_score / 100)),  # 2-10%
            'take_profit_pct': 0.05 + (risk_score / 50),  # 5-25%
            'max_daily_trades': int(2 + risk_score),  # 2-12 trades
            'allow_shorts': risk_score >= 6,
            'allow_options': risk_score >= 7
        }
    
    def assess_portfolio_risk(self, portfolio_df):
        """
        Assess risk metrics of a portfolio
        
        Args:
            portfolio_df (pd.DataFrame): Portfolio holdings and prices
            
        Returns:
            dict: Risk metrics
        """
        returns = portfolio_df['close'].pct_change().dropna()
        
        # Calculate risk metrics
        volatility = returns.std() * np.sqrt(252)  # Annualized
        var_95 = returns.quantile(0.05)  # 5% VaR
        cvar_95 = returns[returns <= var_95].mean()  # Conditional VaR
        max_drawdown = self._calculate_max_drawdown(portfolio_df['close'])
        
        return {
            'volatility': round(volatility * 100, 2),
            'var_95': round(var_95 * 100, 2),
            'cvar_95': round(cvar_95 * 100, 2),
            'max_drawdown': round(max_drawdown * 100, 2),
            'risk_level': self._classify_risk_level(volatility)
        }
    
    def _calculate_max_drawdown(self, prices):
        """Calculate maximum drawdown"""
        cumulative = prices / prices.iloc[0]
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max
        return drawdown.min()
    
    def _classify_risk_level(self, volatility):
        """Classify risk level based on volatility"""
        if volatility < 0.15:
            return "Low"
        elif volatility < 0.30:
            return "Medium"
        elif volatility < 0.50:
            return "High"
        else:
            return "Very High"


def create_sample_profile(risk_level='moderate'):
    """
    Create a sample risk profile for testing
    
    Args:
        risk_level (str): 'conservative', 'moderate', or 'aggressive'
        
    Returns:
        dict: Sample risk profile
    """
    profiles = {
        'conservative': {
            'risk_tolerance': 3,
            'investment_horizon': 6,
            'experience_level': 2,
            'risk_score': 3.5,
            'category': 'Conservative'
        },
        'moderate': {
            'risk_tolerance': 5,
            'investment_horizon': 12,
            'experience_level': 3,
            'risk_score': 6.0,
            'category': 'Moderate'
        },
        'aggressive': {
            'risk_tolerance': 9,
            'investment_horizon': 24,
            'experience_level': 4,
            'risk_score': 8.5,
            'category': 'Aggressive'
        }
    }
    
    return profiles.get(risk_level, profiles['moderate'])
