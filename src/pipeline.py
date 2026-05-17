"""Pipeline orchestrator — wires 5 agents together with structured data passing."""

import json
import time
from dataclasses import dataclass, field
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.llm.client import LLMClient, LLMConfig
from src.agents import parser, spec_agent, prover, checker, reporter
from src.utils import collect_source_files, format_files_for_prompt

console = Console()


@dataclass
class PipelineResult:
    parser_output: dict = field(default_factory=dict)
    spec_output: dict = field(default_factory=dict)
    prover_output: dict = field(default_factory=dict)
    checker_output: dict = field(default_factory=dict)
    reporter_output: dict = field(default_factory=dict)
    token_usage: dict = field(default_factory=dict)
    elapsed_seconds: float = 0.0
    errors: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return len(self.errors) == 0

    @property
    def verdict(self) -> str:
        return self.reporter_output.get("verification_verdict", {}).get("overall", "unknown")


class Pipeline:
    """LogicFlow pipeline: Parser -> SpecAgent -> Prover -> Checker -> Reporter."""

    def __init__(self, config: LLMConfig | None = None):
        self.client = LLMClient(config)
        self.result = PipelineResult()

    def run(self, target_dir: str, dry_run: bool = False) -> PipelineResult:
        """Execute the full 5-agent pipeline on a target directory."""
        t0 = time.time()

        # Stage 1: Parse
        console.print(Panel.fit("[bold blue]STAGE 1/5: Parser Agent[/] — analyzing code structure", border_style="blue"))
        files = collect_source_files(target_dir)
        if not files:
            self.result.errors.append("No source files found in target directory")
            return self.result
        source_text = format_files_for_prompt(files)
        self.result.parser_output = parser.run(source_text, self.client)
        self._print_parser_summary()

        if dry_run:
            self.result.elapsed_seconds = time.time() - t0
            return self.result

        # Stage 2: Specify
        console.print(Panel.fit("[bold yellow]STAGE 2/5: SpecAgent[/] — generating formal specifications", border_style="yellow"))
        self.result.spec_output = spec_agent.run(self.result.parser_output, self.client)
        self._print_spec_summary()

        # Stage 3: Prove
        console.print(Panel.fit("[bold green]STAGE 3/5: Prover Agent[/] — attempting formal proofs", border_style="green"))
        self.result.prover_output = prover.run(self.result.spec_output, self.client)
        self._print_prover_summary()

        # Stage 4: Check
        console.print(Panel.fit("[bold magenta]STAGE 4/5: Checker Agent[/] — verifying safety properties", border_style="magenta"))
        self.result.checker_output = checker.run(
            self.result.parser_output,
            self.result.prover_output,
            self.client,
        )
        self._print_checker_summary()

        # Stage 5: Report
        console.print(Panel.fit("[bold red]STAGE 5/5: Reporter Agent[/] — generating verification report", border_style="red"))
        self.result.reporter_output = reporter.run(
            self.result.parser_output,
            self.result.spec_output,
            self.result.prover_output,
            self.result.checker_output,
            self.client,
        )
        self._print_reporter_summary()

        self.result.elapsed_seconds = time.time() - t0
        self._print_final_summary()
        return self.result

    def _print_parser_summary(self):
        r = self.result.parser_output
        cf = r.get("control_flow", {})
        table = Table(title="Parser Analysis")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="magenta")
        for key in ["total_functions", "total_branches", "total_loops", "max_nesting_depth"]:
            table.add_row(key.replace("_", " ").title(), str(cf.get(key, "?")))
        table.add_row("Has Recursion", str(cf.get("has_recursion", "?")))
        table.add_row("Has Concurrency", str(cf.get("has_concurrency", "?")))
        console.print(table)
        invs = r.get("invariants", [])
        console.print(f"[cyan]Invariants identified:[/] {len(invs)}")
        if r.get("summary"):
            console.print(f"[dim]{r['summary']}[/dim]")

    def _print_spec_summary(self):
        s = self.result.spec_output
        specs = s.get("specifications", [])
        total_pc = sum(len(sp.get("pre_conditions", [])) for sp in specs)
        total_post = sum(len(sp.get("post_conditions", [])) for sp in specs)
        total_li = sum(len(sp.get("loop_invariants", [])) for sp in specs)
        console.print(f"[yellow]Functions specified:[/] {len(specs)}")
        console.print(f"[yellow]Pre-conditions:[/] {total_pc}")
        console.print(f"[yellow]Post-conditions:[/] {total_post}")
        console.print(f"[yellow]Loop invariants:[/] {total_li}")
        if s.get("verification_strategy", {}).get("approach"):
            console.print(f"[yellow]Strategy:[/] {s['verification_strategy']['approach']}")

    def _print_prover_summary(self):
        p = self.result.prover_output
        results = p.get("proof_results", [])
        proved = sum(1 for r in results if r.get("status") == "proved")
        disproved = sum(1 for r in results if r.get("status") == "disproved")
        inconclusive = sum(1 for r in results if r.get("status") == "inconclusive")
        cex = p.get("counterexamples_found", [])
        console.print(f"[green]Proofs attempted:[/] {len(results)}")
        console.print(f"[green]Proved:[/] {proved}  [yellow]Disproved:[/] {disproved}  [red]Inconclusive:[/] {inconclusive}")
        console.print(f"[red]Counterexamples found:[/] {len(cex)}")
        cov = p.get("verification_coverage", {})
        if cov.get("coverage_percentage"):
            console.print(f"[green]Coverage:[/] {cov['coverage_percentage']}")

    def _print_checker_summary(self):
        c = self.result.checker_output
        for dim in ["type_safety", "null_safety", "resource_safety", "concurrency_safety"]:
            data = c.get(dim, {})
            status = data.get("status", "?")
            issues = len(data.get("issues", []))
            color = "green" if status == "safe" else "red"
            console.print(f"[{color}]{dim.replace('_', ' ').title()}:[/] {status} ({issues} issues)")
        overall = c.get("overall_safety_assessment", {})
        if overall.get("risk_level"):
            console.print(f"[bold]Risk level:[/] {overall['risk_level']}")

    def _print_reporter_summary(self):
        r = self.result.reporter_output
        verdict = r.get("verification_verdict", {})
        console.print(f"[red]Verdict:[/] [bold]{verdict.get('overall', 'unknown').upper()}[/]")
        console.print(f"[red]Confidence:[/] {verdict.get('confidence', '?')}")
        props = r.get("property_summary", {})
        if props:
            console.print(f"[dim]Properties: {props.get('proved', '?')} proved, "
                          f"{props.get('disproved', '?')} disproved, "
                          f"{props.get('inconclusive', '?')} inconclusive[/dim]")
        recs = r.get("recommendations", [])
        if recs:
            console.print(f"[dim]Recommendations: {len(recs)}[/dim]")

    def _print_final_summary(self):
        console.print()
        console.print(Panel.fit(
            f"[bold]Verification Complete[/]\n"
            f"Time: {self.result.elapsed_seconds:.1f}s\n"
            f"Verdict: {self.result.verdict.upper()}\n"
            f"Errors: {len(self.result.errors)}",
            border_style="green" if self.result.success else "red"
        ))

    def save_report(self, path: str):
        """Save the full pipeline result as JSON."""
        with open(path, "w", encoding="utf-8") as f:
            json.dump({
                "parser_output": self.result.parser_output,
                "spec_output": self.result.spec_output,
                "prover_output": self.result.prover_output,
                "checker_output": self.result.checker_output,
                "reporter_output": self.result.reporter_output,
                "elapsed_seconds": self.result.elapsed_seconds,
                "errors": self.result.errors,
            }, f, ensure_ascii=False, indent=2)
        console.print(f"[green]Report saved to {path}[/]")
