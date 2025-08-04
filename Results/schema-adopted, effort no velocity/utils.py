"""Utility functions for the workout tracker"""

def lbs_to_kg(weight_lbs: float) -> float:
    """Convert weight from pounds to kilograms"""
    return weight_lbs / 2.20462

def kg_to_lbs(weight_kg: float) -> float:
    """Convert weight from kilograms to pounds"""
    return weight_kg * 2.20462

def format_weight(weight: float, unit: str = 'kg', precision: int = 1) -> str:
    """Format weight with unit"""
    return f"{round(weight, precision)} {unit}"

def validate_effort_rating(rating: int) -> bool:
    """Validate that an effort rating is between 1 and 10"""
    return 1 <= rating <= 10

def calculate_relative_intensity(effort_rating: int) -> float:
    """Calculate relative intensity from effort rating (1-10)"""
    return effort_rating / 10.0

def calculate_strain_score(reps: int, effort_rating: int) -> float:
    """Calculate strain score from reps and effort rating"""
    return reps * effort_rating

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable string"""
    minutes = int(seconds // 60)
    hours = minutes // 60
    minutes = minutes % 60
    
    if hours > 0:
        return f"{hours}h {minutes}m"
    return f"{minutes}m"