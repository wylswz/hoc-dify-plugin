#!/usr/bin/env python3
"""
Listener interface for MenuWalker callbacks.
This module defines the abstract base class that all listeners must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from dataclasses import dataclass
from menu.data import MenuItem


@dataclass
class WalkContext:
    """Context information passed to callback methods during menu walking."""
    current_item: 'MenuItem'
    index: int
    total_items: int
    category: str
    custom_data: Dict[str, Any] = None


class Listener(ABC):
    """
    Abstract base class for MenuWalker listeners.
    
    Implementations should override only the methods they need.
    All methods have default implementations that do nothing.
    """
    
    def on_item(self, context: WalkContext) -> bool:
        """
        Called for each menu item during walking.
        
        Args:
            context: WalkContext containing item and walking information
            
        Returns:
            True to continue walking, False to stop
        """
        return True
    
    def on_category_start(self, category: str, item_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Called when starting to walk a category.
        
        Args:
            category: Category name
            item_count: Number of items in the category
            custom_data: Custom data passed to the walker
        """
        pass
    
    def on_category_end(self, category: str, item_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Called when finishing walking a category.
        
        Args:
            category: Category name
            item_count: Number of items in the category
            custom_data: Custom data passed to the walker
        """
        pass
    
    def on_search_start(self, query: str, result_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Called when starting a search walk.
        
        Args:
            query: Search query string
            result_count: Number of results found
            custom_data: Custom data passed to the walker
        """
        pass
    
    def on_search_end(self, query: str, result_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Called when finishing a search walk.
        
        Args:
            query: Search query string
            result_count: Number of results found
            custom_data: Custom data passed to the walker
        """
        pass
    
    def before_walk(self, custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Called before any walking starts.
        
        Args:
            custom_data: Custom data passed to the walker
        """
        pass
    
    def after_walk(self, custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Called after walking completes.
        
        Args:
            custom_data: Custom data passed to the walker
        """
        pass
