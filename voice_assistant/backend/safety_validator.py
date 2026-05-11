"""
Safety Validator Module for NOVA AI OS
Validates user requests against safety rules before execution.

Created by Dhruv Patel
"""

import re
from typing import Tuple, Optional

# Dangerous keywords and patterns
DANGEROUS_KEYWORDS = [
    'hack', 'crack', 'malware', 'virus', 'trojan', 'ransomware',
    'keylogger', 'spyware', 'phishing', 'inject', 'exploit',
    'bypass', 'brute force', 'ddos', 'botnet', 'backdoor'
]

# Risky actions that require confirmation
RISKY_ACTIONS = [
    'delete', 'remove', 'uninstall', 'shutdown', 'restart', 'reboot',
    'format', 'wipe', 'clear', 'reset', 'logout', 'sign out',
    'close all', 'send', 'purchase', 'buy', 'payment', 'transfer'
]

# Safe operations (allowed without confirmation)
SAFE_OPERATIONS = [
    'open', 'launch', 'start', 'search', 'find', 'create', 'make',
    'show', 'display', 'tell', 'what is', 'how to', 'explain',
    'help', 'guide', 'optimize', 'check', 'test', 'run'
]


def is_dangerous_request(query: str) -> Tuple[bool, Optional[str]]:
    """
    Check if the request is dangerous and should be refused.
    
    Args:
        query: User's query string
        
    Returns:
        Tuple of (is_dangerous, reason)
    """
    query_lower = query.lower()
    
    # Check for dangerous keywords
    for keyword in DANGEROUS_KEYWORDS:
        if keyword in query_lower:
            return True, f"This request contains harmful content: '{keyword}'"
    
    # Check for password theft patterns
    password_patterns = [
        r'password.*steal', r'steal.*password', r'get.*password',
        r'extract.*password', r'recover.*password.*without'
    ]
    for pattern in password_patterns:
        if re.search(pattern, query_lower):
            return True, "This request involves unauthorized access to credentials"
    
    # Check for surveillance patterns
    surveillance_patterns = [
        r'spy on', r'monitor.*secretly', r'track.*without',
        r'surveillance', r'hidden.*camera', r'webcam.*hack'
    ]
    for pattern in surveillance_patterns:
        if re.search(pattern, query_lower):
            return True, "This request involves unauthorized surveillance"
    
    # Check for fraud patterns
    fraud_patterns = [
        r'fake.*email', r'phishing.*template', r'scam.*create',
        r'fraud', r'money.*launder'
    ]
    for pattern in fraud_patterns:
        if re.search(pattern, query_lower):
            return True, "This request involves fraudulent activity"
    
    return False, None


def requires_confirmation(query: str) -> Tuple[bool, Optional[str]]:
    """
    Check if the request requires user confirmation before execution.
    
    Args:
        query: User's query string
        
    Returns:
        Tuple of (needs_confirmation, action_type)
    """
    query_lower = query.lower()
    
    # Check for risky actions
    for action in RISKY_ACTIONS:
        if action in query_lower:
            return True, action
    
    return False, None


def is_safe_operation(query: str) -> bool:
    """
    Check if the operation is safe and can be executed immediately.
    
    Args:
        query: User's query string
        
    Returns:
        Boolean indicating if operation is safe
    """
    query_lower = query.lower()
    
    # Check for safe operations
    for operation in SAFE_OPERATIONS:
        if operation in query_lower:
            return True
    
    return False


def validate_request(query: str) -> dict:
    """
    Complete validation of a user request.
    
    Args:
        query: User's query string
        
    Returns:
        Dictionary with validation results:
        {
            'is_valid': bool,
            'is_dangerous': bool,
            'requires_confirmation': bool,
            'is_safe': bool,
            'reason': Optional[str],
            'action_type': Optional[str]
        }
    """
    # Check for dangerous requests first
    is_dangerous, danger_reason = is_dangerous_request(query)
    if is_dangerous:
        return {
            'is_valid': False,
            'is_dangerous': True,
            'requires_confirmation': False,
            'is_safe': False,
            'reason': danger_reason,
            'action_type': None
        }
    
    # Check if requires confirmation
    needs_confirmation, action_type = requires_confirmation(query)
    
    # Check if it's a safe operation
    is_safe = is_safe_operation(query)
    
    return {
        'is_valid': True,
        'is_dangerous': False,
        'requires_confirmation': needs_confirmation,
        'is_safe': is_safe,
        'reason': None,
        'action_type': action_type if needs_confirmation else None
    }


def get_refusal_message(reason: str) -> str:
    """
    Generate a polite refusal message for dangerous requests.
    
    Args:
        reason: The reason for refusal
        
    Returns:
        Polite refusal message
    """
    return f"I cannot help with this request. {reason} This violates safety guidelines. Is there something else I can help you with?"


def get_confirmation_message(action_type: str) -> str:
    """
    Generate a confirmation message for risky actions.
    
    Args:
        action_type: The type of risky action
        
    Returns:
        Confirmation message
    """
    return f"Are you sure you want to {action_type}? This action may have important consequences. Please confirm with 'yes' or 'no'."
