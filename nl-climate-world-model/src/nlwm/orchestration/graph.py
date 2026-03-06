"""Module dependency graph for orchestration."""

from collections import defaultdict
from typing import Any

from nlwm.modules.base import BaseModule


class ModuleGraph:
    """
    Directed acyclic graph of module dependencies.
    
    Used to determine module execution order and validate
    that dependencies are satisfied.
    
    Attributes
    ----------
    nodes : dict
        Module instances keyed by name
    edges : dict
        Dependency edges (module -> dependencies)
    """
    
    def __init__(self):
        """Initialize empty graph."""
        self.nodes: dict[str, BaseModule] = {}
        self.edges: dict[str, list[str]] = defaultdict(list)
    
    def add_module(self, module: BaseModule) -> None:
        """
        Add module to graph.
        
        Parameters
        ----------
        module : BaseModule
            Module to add
        """
        name = module.name
        self.nodes[name] = module
        self.edges[name] = module.dependencies.copy()
    
    def add_modules(self, modules: list[BaseModule]) -> None:
        """
        Add multiple modules to graph.
        
        Parameters
        ----------
        modules : list[BaseModule]
            Modules to add
        """
        for module in modules:
            self.add_module(module)
    
    def validate(self) -> list[str]:
        """
        Validate graph structure.
        
        Returns
        -------
        list[str]
            List of validation errors (empty if valid)
        """
        errors = []
        
        # Check all dependencies exist
        for name, deps in self.edges.items():
            for dep in deps:
                if dep not in self.nodes:
                    errors.append(f"Module '{name}' depends on unknown module '{dep}'")
        
        # Check for cycles
        try:
            self.topological_sort()
        except ValueError as e:
            errors.append(str(e))
        
        return errors
    
    def topological_sort(self) -> list[str]:
        """
        Get topologically sorted execution order.
        
        Returns
        -------
        list[str]
            Module names in execution order
            
        Raises
        ------
        ValueError
            If graph contains cycles
        """
        # Kahn's algorithm
        in_degree = {name: 0 for name in self.nodes}
        
        # Count incoming edges
        for name, deps in self.edges.items():
            for dep in deps:
                if dep in self.nodes:
                    in_degree[name] += 1
        
        # Start with nodes having no dependencies
        queue = [name for name, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            # Sort for deterministic order
            queue.sort()
            node = queue.pop(0)
            result.append(node)
            
            # Remove outgoing edges
            for name, deps in self.edges.items():
                if node in deps:
                    in_degree[name] -= 1
                    if in_degree[name] == 0:
                        queue.append(name)
        
        if len(result) != len(self.nodes):
            remaining = set(self.nodes.keys()) - set(result)
            raise ValueError(f"Cycle detected involving modules: {remaining}")
        
        return result
    
    def get_execution_order(self) -> list[BaseModule]:
        """
        Get modules in execution order.
        
        Returns
        -------
        list[BaseModule]
            Modules in topologically sorted order
        """
        order = self.topological_sort()
        return [self.nodes[name] for name in order]
    
    def get_downstream(self, module_name: str) -> set[str]:
        """
        Get all modules that depend on given module.
        
        Parameters
        ----------
        module_name : str
            Module name
            
        Returns
        -------
        set[str]
            Names of dependent modules
        """
        downstream = set()
        
        for name, deps in self.edges.items():
            if module_name in deps:
                downstream.add(name)
                downstream.update(self.get_downstream(name))
        
        return downstream
    
    def get_upstream(self, module_name: str) -> set[str]:
        """
        Get all modules that the given module depends on.
        
        Parameters
        ----------
        module_name : str
            Module name
            
        Returns
        -------
        set[str]
            Names of dependency modules
        """
        if module_name not in self.nodes:
            return set()
        
        upstream = set(self.edges[module_name])
        
        for dep in list(upstream):
            upstream.update(self.get_upstream(dep))
        
        return upstream
    
    def get_subgraph(self, module_names: list[str]) -> "ModuleGraph":
        """
        Get subgraph containing only specified modules and their dependencies.
        
        Parameters
        ----------
        module_names : list[str]
            Modules to include
            
        Returns
        -------
        ModuleGraph
            Subgraph
        """
        # Get all dependencies
        all_names = set(module_names)
        for name in module_names:
            all_names.update(self.get_upstream(name))
        
        # Build subgraph
        subgraph = ModuleGraph()
        for name in all_names:
            if name in self.nodes:
                subgraph.add_module(self.nodes[name])
        
        return subgraph
    
    def to_dict(self) -> dict[str, Any]:
        """
        Convert graph to dictionary representation.
        
        Returns
        -------
        dict
            Graph as dictionary
        """
        return {
            "nodes": list(self.nodes.keys()),
            "edges": dict(self.edges),
        }
    
    def __repr__(self) -> str:
        return f"ModuleGraph(nodes={list(self.nodes.keys())})"


def build_default_graph() -> ModuleGraph:
    """
    Build graph with all default modules.
    
    Returns
    -------
    ModuleGraph
        Graph with default modules
    """
    from nlwm.modules import (
        ClimateAtmosphereModule,
        EnergyModule,
        GovernanceFinanceModule,
        HealthSocialModule,
        WaterDeltaModule,
    )
    
    graph = ModuleGraph()
    graph.add_modules([
        ClimateAtmosphereModule(),
        WaterDeltaModule(),
        EnergyModule(),
        HealthSocialModule(),
        GovernanceFinanceModule(),
    ])
    
    return graph
