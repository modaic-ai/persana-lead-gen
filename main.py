from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.widgets import Footer, Header, SelectionList, Button, TextArea, Markdown
from textual.containers import VerticalScroll, Horizontal
from textual.binding import Binding
from textual.widgets.selection_list import Selection  # needed to build options
from dataclasses import dataclass
from textual.events import Key


@dataclass
class UIState:
    company_description: str
    target_customer: str
    profiles: list[tuple[str, int, bool | None]]


state = UIState(
    company_description="",
    target_customer="",
    profiles=[
        ("Falken's Maze", 0, True),
        ("Black Jack", 1, None),
        ("Gin Rummy", 2, None),
        ("Hearts", 3, None),
        ("Bridge", 4, None),
        ("Checkers", 5, None),
        ("Chess", 6, True),
        ("Poker", 7, None),
        ("Fighter Combat", 8, True),
    ],
)


class StartScreen(Screen):
    BINDINGS = [("ctrl+s", "start", "Start")]
    # CSS_PATH = "dom.tcss"

    def compose(self) -> ComposeResult:
        yield Header()
        yield TextArea(placeholder="Enter your company description", id="company")
        yield TextArea(placeholder="Enter your target customer", id="customer")
        yield Button("Start", classes="buttons", id="start", action="start")
        yield Footer()

    def action_start(self) -> None:
        company = self.query_one("#company", TextArea).text
        customer = self.query_one("#customer", TextArea).text
        state.company_description = company
        state.target_customer = customer
        self.app.push_screen("select")


class SelectScreen(Screen):
    BINDINGS = [
        Binding(
            key="left",
            action="app.push_screen('start')",
            description="Back",
            priority=True,
        ),
        Binding(
            key="right",
            action="view_profile",
            description="View Profile",
            priority=True,
        ),
        Binding(key="ctrl+r", action="refine", description="Refine", priority=True),
        Binding(key="ctrl+s", action="submit", description="Submit", priority=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield VerticalScroll(SelectionList[int](id="profiles"))
        yield TextArea(placeholder="Feedback for next search", id="feedback")
        yield Horizontal(
            Button("Refine", id="refine", action="refine"),
            Button("Submit", id="submit", action="submit"),
            classes="buttons",
        )
        yield Footer()

    def on_mount(self) -> None:
        self.refresh_profiles()

    def action_refine(self) -> None:
        pass

    def action_submit(self) -> None:
        # self.app.push_screen("start")
        self.app.exit()
        # self.app.action_quit()

    def action_view_profile(self) -> None:
        self.app.push_screen("profile")

    def refresh_profiles(self) -> None:
        sl = self.query_one("#profiles", SelectionList)
        sl.clear_options()
        # each tuple is (label, value, optional_selected)
        for label, value, selected in state.profiles:
            sl.add_option(Selection(label, value, bool(selected)))

    def on_key(self, event: Key) -> None:
        pass
        # if event.key == "right":
        #     self.app.push_screen("profile")


class ProfileScreen(Screen):
    BINDINGS = [("left", "app.push_screen('select')", "Back")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Markdown(markdown="# Hello \n **world**", id="profile")
        yield Footer()

    # def on_key(self, event: Key) -> None:
    #     if event.key == "left":
    #         self.app.push_screen("select")


class PersanaApp(App):
    SCREENS = {"start": StartScreen, "select": SelectScreen, "profile": ProfileScreen}
    BINDINGS = [
        Binding(key="escape", action="quit", description="Quit"),
    ]
    CSS = """
    Horizontal {
        height: 3; 
    }

    Button {
        width: 1fr;   /* 👈 expands equally like flex:1 */
        margin: 1;
        background: #bae0f5;
    }
    #start{
        height: 3;
    }
    """

    def compose(self) -> ComposeResult:
        yield StartScreen()

    def on_mount(self) -> None:
        self.push_screen("start")


if __name__ == "__main__":
    app = PersanaApp()
    app.run()
