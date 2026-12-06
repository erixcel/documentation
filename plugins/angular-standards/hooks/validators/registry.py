"""Registro de los doce validadores Stop de Erixcel Angular."""
from validators.architecture import validate_architecture
from validators.pages import validate_pages
from validators.layouts import validate_layouts
from validators.components import validate_components
from validators.services import validate_services
from validators.functions import validate_functions
from validators.interfaces import validate_interfaces
from validators.enums import validate_enums
from validators.guards import validate_guards
from validators.routes import validate_routes
from validators.templates import validate_templates
from validators.styles import validate_styles

CHECKS = {
    "architecture": validate_architecture,
    "pages": validate_pages,
    "layouts": validate_layouts,
    "components": validate_components,
    "services": validate_services,
    "functions": validate_functions,
    "interfaces": validate_interfaces,
    "enums": validate_enums,
    "guards": validate_guards,
    "routes": validate_routes,
    "templates": validate_templates,
    "styles": validate_styles,
}
