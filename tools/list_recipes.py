from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from menu.menu import Menu
from menu.menu_walker import MenuWalker


class ListRecipesTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            # Get parameters
            category = tool_parameters.get('category')
            limit = tool_parameters.get('limit', 20)
            
            # Initialize menu and load recipes
            menu = Menu('cooklikehoc')
            menu.scan_and_register_menus()
            
            # Get recipes
            if category:
                # Filter by category
                if category in menu.categories:
                    recipe_names = menu.categories[category][:limit]
                    recipes = []
                    for name in recipe_names:
                        item = menu.get_menu_item(name)
                        if item:
                            recipes.append({
                                'name': item.name,
                                'category': item.category,
                                'ingredients_count': len(item.ingredients),
                                'steps_count': len(item.steps)
                            })
                    
                    yield self.create_json_message({
                        'success': True,
                        'category': category,
                        'total_recipes': len(recipes),
                        'recipes': recipes
                    })
                else:
                    available_categories = list(menu.categories.keys())
                    yield self.create_json_message({
                        'success': False,
                        'error': f'Category "{category}" not found',
                        'available_categories': available_categories
                    })
            else:
                # List all recipes
                all_recipes = []
                count = 0
                for name, item in menu.menu_items.items():
                    if count >= limit:
                        break
                    all_recipes.append({
                        'name': item.name,
                        'category': item.category,
                        'ingredients_count': len(item.ingredients),
                        'steps_count': len(item.steps)
                    })
                    count += 1
                
                yield self.create_json_message({
                    'success': True,
                    'total_recipes': len(all_recipes),
                    'total_available': len(menu.menu_items),
                    'categories': list(menu.categories.keys()),
                    'recipes': all_recipes
                })
                
        except Exception as e:
            yield self.create_json_message({
                'success': False,
                'error': f'Failed to list recipes: {str(e)}'
            })
