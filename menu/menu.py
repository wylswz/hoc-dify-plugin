import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
from menu.listener import Listener, WalkContext
from menu.menu_walker import MenuWalker
from menu.data import MenuItem

# Set up logger
from loguru import logger



class Menu(Listener):
    """Menu management class that scans and registers all menu items from the cooklikehoc directory."""
    
    def __init__(self, cooklikehoc_path: str = "cooklikehoc"):
        """
        Initialize the Menu class.
        
        Args:
            cooklikehoc_path: Path to the cooklikehoc directory
            walker: MenuWalker instance
        """
        self.cooklikehoc_path = Path(cooklikehoc_path)
        self.menu_items: Dict[str, MenuItem] = {}
        self.categories: Dict[str, List[str]] = {}
        self.walker = MenuWalker()
        self.walker.register(self)
        
    def scan_and_register_menus(self) -> None:
        """Scan the cooklikehoc directory and register all menu items using walker."""
        if self.walker:
            # Just call walker.walk() - Menu will update itself via callbacks
            self.walker.walk(filesystem_path=str(self.cooklikehoc_path))
        else:
            logger.warning("No walker provided - cannot scan menus")
        
        logger.info(f"Total menu items registered: {len(self.menu_items)}")
        logger.info(f"Categories found: {list(self.categories.keys())}")
    
    # Listener interface implementations  
    def on_item(self, context: WalkContext) -> bool:
        menu_item = context.current_item
        print(menu_item)
        self.menu_items[menu_item.name] = menu_item
        if menu_item.category not in self.categories:
            self.categories[menu_item.category] = []
        self.categories[menu_item.category].append(menu_item.name)
        logger.debug(f"Registered: {menu_item.name}")
        return True
    
    def before_walk(self, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    def on_category_start(self, category: str, item_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    def on_category_end(self, category: str, item_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    def on_search_start(self, query: str, result_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    def on_search_end(self, query: str, result_count: int, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    def before_walk(self, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    def after_walk(self, custom_data: Optional[Dict[str, Any]] = None) -> None:
        pass
    
    
    def get_menu_item(self, name: str) -> Optional[MenuItem]:
        """Get a menu item by name."""
        return self.menu_items.get(name)
    
    def get_category_items(self, category: str) -> List[str]:
        """Get all menu item names in a category."""
        return self.categories.get(category, [])
    
    def get_all_categories(self) -> List[str]:
        """Get all category names."""
        return list(self.categories.keys())
    
    def get_all_menu_names(self) -> List[str]:
        """Get all menu item names."""
        return list(self.menu_items.keys())
    
    def search_menus(self, query: str) -> List[MenuItem]:
        """
        Search for menu items containing the query in name, ingredients, or steps.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching MenuItem objects
        """
        query_lower = query.lower()
        results = []
        
        for menu_item in self.menu_items.values():
            # Search in name
            if query_lower in menu_item.name.lower():
                results.append(menu_item)
                continue
                
            # Search in ingredients
            for ingredient in menu_item.ingredients:
                if query_lower in ingredient.lower():
                    results.append(menu_item)
                    break
                    
            # Search in steps
            for step in menu_item.steps:
                if query_lower in step.lower():
                    results.append(menu_item)
                    break
        
        return results
    
    def print_menu_summary(self) -> None:
        """Print a summary of all registered menus."""
        logger.info("=== Menu Summary ===")
        logger.info(f"Total items: {len(self.menu_items)}")
        logger.info(f"Categories: {len(self.categories)}")
        
        for category, items in self.categories.items():
            logger.info(f"{category} ({len(items)} items):")
            for item_name in sorted(items):
                logger.info(f"  - {item_name}")
