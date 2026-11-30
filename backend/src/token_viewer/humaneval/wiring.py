"""Which controller the comparison uses: the one place to plug in your own.

The token viewer keeps its own wiring.py. This module does the same for the
comparison, so that adding the comparison changes no line of the other one.
"""

from token_viewer.humaneval.controller import ComparisonController
from token_viewer.humaneval.fake_controller import FakeComparisonController


def build_comparison_controller() -> ComparisonController:
    """Return a new controller for the comparison, with its model."""
    # Importing api.py calls this, also in the token viewer's route tests:
    # keep it quick and offline. Read the store when a command runs, not here.
    # One route test asks the mounted comparison for its view-model: your
    # controller's view_model() must also work before any run exists.
    # Yours: replace FakeComparisonController() with your own controller,
    # built on your model, both in modules of your own in this package.
    return FakeComparisonController()
