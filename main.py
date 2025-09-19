from dify_plugin import Plugin, DifyPluginEnv
from menu import menu



plugin = Plugin(DifyPluginEnv(MAX_REQUEST_TIMEOUT=120))

if __name__ == '__main__':
    menu.scan_and_register_menus()
    plugin.run()
