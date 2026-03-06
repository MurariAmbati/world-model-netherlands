"""Custom exceptions for NLWM."""


class NLWMError(Exception):
    """Base exception for NLWM."""
    pass


class ConfigError(NLWMError):
    """Configuration error."""
    pass


class DataError(NLWMError):
    """Data loading or processing error."""
    pass


class RegistryError(NLWMError):
    """Registry lookup error."""
    pass


class ModuleError(NLWMError):
    """Module execution error."""
    pass


class ValidationError(NLWMError):
    """Validation error."""
    pass


class DependencyError(NLWMError):
    """Missing dependency error."""
    pass


class IndicatorNotFoundError(RegistryError):
    """Indicator not found in registry."""
    
    def __init__(self, indicator_id: str):
        self.indicator_id = indicator_id
        super().__init__(f"Indicator not found: {indicator_id}")


class DatasetNotFoundError(RegistryError):
    """Dataset not found in registry."""
    
    def __init__(self, dataset_id: str):
        self.dataset_id = dataset_id
        super().__init__(f"Dataset not found: {dataset_id}")


class MissingInputError(ModuleError):
    """Required input not available."""
    
    def __init__(self, module_name: str, input_id: str):
        self.module_name = module_name
        self.input_id = input_id
        super().__init__(f"Module '{module_name}' missing required input: {input_id}")


class CircularDependencyError(ModuleError):
    """Circular dependency detected in module graph."""
    
    def __init__(self, modules: list[str]):
        self.modules = modules
        super().__init__(f"Circular dependency: {' -> '.join(modules)}")
