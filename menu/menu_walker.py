#!/usr/bin/env python3
"""
MenuWalker class for walking through menu items with Listener pattern.
This class provides filesystem scanning and menu item processing.
"""

import logging
import re
from pathlib import Path
from typing import List, Optional, Dict, Any
from menu.data import MenuItem
from menu.listener import Listener, WalkContext

# Set up logger
logger = logging.getLogger(__name__)


class MenuWalker:
    """
    MenuWalker class that provides filesystem menu scanning with Listener pattern.
    """
    
    def __init__(self):
        """
        Initialize the MenuWalker.
        
        Args:
            menu: Menu instance to walk through
        """
        self.listeners: List[Listener] = []
        
    def register(self, listener: Listener) -> None:
        """
        Register a listener for menu walking events.
        
        Args:
            listener: Listener implementation to register
        """
        if listener not in self.listeners:
            self.listeners.append(listener)
            logger.debug(f"Registered listener: {type(listener).__name__}")
    
    def unregister(self, listener: Listener) -> None:
        """
        Unregister a listener.
        
        Args:
            listener: Listener implementation to unregister
        """
        if listener in self.listeners:
            self.listeners.remove(listener)
            logger.debug(f"Unregistered listener: {type(listener).__name__}")
    
    def clear_listeners(self) -> None:
        """Clear all registered listeners."""
        self.listeners.clear()
        logger.debug("Cleared all listeners")
    
    def walk(self, 
             filesystem_path: Optional[str] = None,
             custom_data: Optional[Dict[str, Any]] = None) -> None:
        """
        Walk through filesystem and parse menu files.
        
        Args:
            filesystem_path: Path to filesystem to scan
            custom_data: Custom data to pass to listeners
        """
        custom_data = custom_data or {}
        
        # Execute before_walk on all listeners
        for listener in self.listeners:
            try:
                listener.before_walk(custom_data)
            except Exception as e:
                logger.error(f"Error in before_walk for {type(listener).__name__}: {e}")
        
        try:
            self._walk_filesystem(filesystem_path or "", custom_data)
        
        finally:
            # Execute after_walk on all listeners
            for listener in self.listeners:
                try:
                    listener.after_walk(custom_data)
                except Exception as e:
                    logger.error(f"Error in after_walk for {type(listener).__name__}: {e}")
    
    def _walk_filesystem(self, filesystem_path: str, custom_data: Dict[str, Any]) -> None:
        """Walk through filesystem and parse menu files."""
        cooklikehoc_path = Path(filesystem_path)
        if not cooklikehoc_path.exists():
            logger.warning(f"Filesystem path not found: {filesystem_path}")
            return
        
        # Scan each category directory and create file items
        for category_dir in cooklikehoc_path.iterdir():
            if category_dir.is_dir() and not category_dir.name.startswith('.'):
                category_name = category_dir.name
                logger.info(f"Processing category: {category_name}")
                
                # Process each markdown file in the category
                for md_file in category_dir.glob("*.md"):
                    if md_file.name.lower() != "readme.md":
                        menu_item = self._parse_menu_file(md_file, category_name)
                        if menu_item:
                            context = WalkContext(
                                current_item=menu_item,
                                index=0,
                                total_items=1,
                                category=category_name,
                                custom_data=custom_data
                            )
                            
                            # Execute on_item on all listeners
                            should_continue = True
                            for listener in self.listeners:
                                try:
                                    if not listener.on_item(context):
                                        should_continue = False
                                        break
                                except Exception as e:
                                    logger.error(f"Error in on_item for {type(listener).__name__}: {e}")
                            
                            if not should_continue:
                                return
    
    def _parse_menu_file(self, file_path, category: str):
        """Parse a markdown menu file and extract menu information."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extract menu name from the first heading
            name_match = re.search(r'^#\s*(.+)$', content, re.MULTILINE)
            if not name_match:
                logger.warning(f"Could not extract name from {file_path}")
                return None
            
            name = name_match.group(1).strip()
            
            # Extract ingredients and steps
            ingredients = self._extract_section(content, "配料")
            steps = self._extract_section(content, "步骤")
            
            return MenuItem(
                name=name,
                category=category,
                file_path=str(file_path),
                content=content,
                ingredients=ingredients,
                steps=steps
            )
            
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {e}")
            return None
    
    def _extract_section(self, content: str, section_name: str):
        """Extract a section from markdown content."""
        items = []
        
        # Look for the section heading
        section_pattern = rf'##\s*{section_name}'
        section_match = re.search(section_pattern, content)
        
        if not section_match:
            return items
        
        # Extract content after the section heading until the next heading
        start_pos = section_match.end()
        remaining_content = content[start_pos:]
        
        # Find the next heading or end of content
        next_heading = re.search(r'^##\s+', remaining_content, re.MULTILINE)
        if next_heading:
            section_content = remaining_content[:next_heading.start()]
        else:
            section_content = remaining_content
        
        # Extract list items (both - and numbered)
        list_items = re.findall(r'^[\s]*[-*]\s*(.+)$', section_content, re.MULTILINE)
        numbered_items = re.findall(r'^[\s]*\d+\.\s*(.+)$', section_content, re.MULTILINE)
        
        # Clean up items
        for item in list_items + numbered_items:
            cleaned_item = item.strip()
            if cleaned_item:
                items.append(cleaned_item)
        
        return items

    def get_listener_info(self) -> List[str]:
        """
        Get information about registered listeners.
        
        Returns:
            List of listener class names
        """
        return [type(listener).__name__ for listener in self.listeners]