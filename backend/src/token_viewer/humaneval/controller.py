"""The comparison's controller interface: the commands its page sends.

The page turns a click into one of these commands and shows the view-model it
returns. The controller reads the store and keeps the choices of both sides;
it renders nothing, calls no provider and runs no model code. The long stages,
such as generating and grading, run as terminal commands in processes of
their own, and the page reads what they stored. The routes in api.py call
these commands.

Yours: write your controller as a subclass of ComparisonController, in a
module of your own in this package, as FakeComparisonController does, and plug
it in at humaneval/wiring.py.
"""

from abc import ABC, abstractmethod

from token_viewer.humaneval.view_models import ComparisonViewModel
from token_viewer.humaneval.vocabulary import Side


class CommandError(Exception):
    """The comparison's controller refused a command, and nothing changed.

    The message says why, in words meant for the user. It is the comparison's
    own, not the one in token_viewer/controller.py: the sub-application turns
    this one into a 400 answer. Any other exception from a command is a bug.
    """


class ComparisonController(ABC):
    """The commands of the comparison. Each returns the new view-model."""

    @abstractmethod
    def view_model(self) -> ComparisonViewModel:
        """Return what the page shows now, without changing anything."""
        ...

    @abstractmethod
    def select_experiment(self, side: Side, key: str) -> ComparisonViewModel:
        """Show an experiment on one side, with one of its runs.

        Args:
            side: The side to change.
            key: An experiment's key, as ExperimentOption.key gives it.
        """
        ...

    @abstractmethod
    def select_run(self, side: Side, key: str) -> ComparisonViewModel:
        """Show another run of the side's experiment.

        Args:
            side: The side to change.
            key: A run's key, as RunOption.key gives it.
        """
        ...

    @abstractmethod
    def select_task(self, task_id: str) -> ComparisonViewModel:
        """Show one task on both sides: input, output and verdicts.

        Args:
            task_id: A task's id, as TaskRow.task_id gives it.
        """
        ...

    @abstractmethod
    def check(self, side: Side) -> ComparisonViewModel:
        """Check one side's experiment: declared revision, today's state, run.

        A short command: it may ask Hugging Face, without a key, and keeps the
        result with a timestamp, but it starts no run. It belongs to the menu
        item Check; without that item, raise CommandError with a sentence that
        says so (HUMANEVAL.md, section 1).

        Args:
            side: The side whose experiment to check.
        """
        ...
