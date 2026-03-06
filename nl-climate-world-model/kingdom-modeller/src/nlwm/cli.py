"""
Command Line Interface for Netherlands Climate World Model

Usage:
    nlwm run --scenario <name> [--start-year 2024] [--end-year 2050]
    nlwm scenarios list
    nlwm scenarios create <name> --base <base_scenario>
    nlwm analyze sensitivity --param <parameter> --output <variable>
"""

import argparse
import sys
from typing import List, Optional


def main(args: Optional[List[str]] = None) -> int:
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Netherlands Climate World Model",
        prog="nlwm"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run a simulation")
    run_parser.add_argument(
        "--scenario", "-s",
        default="baseline",
        help="Scenario name (default: baseline)"
    )
    run_parser.add_argument(
        "--start-year",
        type=int,
        default=2024,
        help="Start year (default: 2024)"
    )
    run_parser.add_argument(
        "--end-year",
        type=int,
        default=2050,
        help="End year (default: 2050)"
    )
    run_parser.add_argument(
        "--output", "-o",
        help="Output file path"
    )
    run_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    
    # Scenarios command
    scenarios_parser = subparsers.add_parser("scenarios", help="Manage scenarios")
    scenarios_subparsers = scenarios_parser.add_subparsers(dest="scenarios_command")
    
    scenarios_subparsers.add_parser("list", help="List available scenarios")
    
    create_parser = scenarios_subparsers.add_parser("create", help="Create new scenario")
    create_parser.add_argument("name", help="Scenario name")
    create_parser.add_argument("--base", default="baseline", help="Base scenario")
    
    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Run analysis")
    analyze_subparsers = analyze_parser.add_subparsers(dest="analyze_command")
    
    sensitivity_parser = analyze_subparsers.add_parser(
        "sensitivity",
        help="Run sensitivity analysis"
    )
    sensitivity_parser.add_argument(
        "--param", "-p",
        required=True,
        help="Parameter to vary"
    )
    sensitivity_parser.add_argument(
        "--output", "-o",
        required=True,
        help="Output variable to track"
    )
    
    # Parse arguments
    parsed_args = parser.parse_args(args)
    
    if parsed_args.command is None:
        parser.print_help()
        return 0
    
    if parsed_args.command == "run":
        return run_simulation(parsed_args)
    elif parsed_args.command == "scenarios":
        return handle_scenarios(parsed_args)
    elif parsed_args.command == "analyze":
        return run_analysis(parsed_args)
    
    return 0


def run_simulation(args) -> int:
    """Run a simulation."""
    from .core.config import Config, PREDEFINED_SCENARIOS
    from .core.simulation import Simulation
    from .modules import get_all_modules
    
    print(f"Running simulation with scenario: {args.scenario}")
    print(f"Time range: {args.start_year} - {args.end_year}")
    
    # Get scenario
    scenario = PREDEFINED_SCENARIOS.get(args.scenario)
    if scenario is None:
        print(f"Error: Scenario '{args.scenario}' not found")
        return 1
    
    # Build config
    config = Config(
        scenario=scenario,
        start_year=args.start_year,
        end_year=args.end_year
    )
    
    # Get modules
    modules = get_all_modules()
    
    # Run simulation
    sim = Simulation(config, modules)
    
    if args.verbose:
        print("Initializing modules...")
    
    results = sim.run()
    
    print(f"Simulation completed.")
    print(f"Final year: {results['end_year']}")
    
    if args.output:
        import json
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"Results saved to: {args.output}")
    
    return 0


def handle_scenarios(args) -> int:
    """Handle scenarios commands."""
    from .core.config import PREDEFINED_SCENARIOS
    
    if args.scenarios_command == "list":
        print("Available scenarios:")
        for name, scenario in PREDEFINED_SCENARIOS.items():
            print(f"  {name}: {scenario.description}")
        return 0
    
    elif args.scenarios_command == "create":
        print(f"Creating scenario '{args.name}' based on '{args.base}'")
        # Implementation would create and save the scenario
        return 0
    
    return 0


def run_analysis(args) -> int:
    """Run analysis commands."""
    if args.analyze_command == "sensitivity":
        print(f"Running sensitivity analysis for parameter: {args.param}")
        print(f"Tracking output: {args.output}")
        # Implementation would run sensitivity analysis
        return 0
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
