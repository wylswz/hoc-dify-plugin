from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from menu.menu import Menu
from menu.menu_walker import MenuWalker


class GetRecipeDetailsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            # Get parameters
            recipe_name = tool_parameters.get('recipe_name')
            
            if not recipe_name:
                yield self.create_json_message({
                    'success': False,
                    'error': 'Recipe name is required'
                })
                return
            
            # Initialize menu and load recipes
            menu = Menu('cooklikehoc')
            menu.scan_and_register_menus()
            
            # Find the recipe
            recipe = menu.get_menu_item(recipe_name)
            
            if recipe:
                yield self.create_json_message({
                    'success': True,
                    'recipe': {
                        'name': recipe.name,
                        'category': recipe.category,
                        'file_path': recipe.file_path,
                        'ingredients': recipe.ingredients,
                        'steps': recipe.steps,
                        'ingredients_count': len(recipe.ingredients),
                        'steps_count': len(recipe.steps),
                        'content': recipe.content
                    }
                })
            else:
                # Recipe not found, try to find similar names
                similar_recipes = []
                recipe_name_lower = recipe_name.lower()
                
                for name, item in menu.menu_items.items():
                    if recipe_name_lower in name.lower():
                        similar_recipes.append(name)
                
                yield self.create_json_message({
                    'success': False,
                    'error': f'Recipe "{recipe_name}" not found',
                    'similar_recipes': similar_recipes[:5],  # Show up to 5 similar recipes
                    'total_available': len(menu.menu_items)
                })
                
        except Exception as e:
            yield self.create_json_message({
                'success': False,
                'error': f'Failed to get recipe details: {str(e)}'
            })
