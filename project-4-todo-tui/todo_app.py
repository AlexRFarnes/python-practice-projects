"""Entry point for the todo TUI.

Textual owns the screen and the event loop. This module starts the app.
Loading tasks and handling keys come after the window can open.
"""

from textual.app import App, ComposeResult


class TodoApp(App):
    """Full-screen todo list. Starts empty until tasks are loaded from disk."""

    def compose(self) -> ComposeResult:
        """Yield the widgets that make up the screen.

        The first screen only needs a place to show the task list. Return type
        is Textual's `ComposeResult`: a generator of widgets.
        https://textual.textualize.io/guide/app/#composing
        """
        raise NotImplementedError


def main() -> None:
    """Create the app and hand control to Textual's event loop."""
    TodoApp().run()


if __name__ == "__main__":
    main()
