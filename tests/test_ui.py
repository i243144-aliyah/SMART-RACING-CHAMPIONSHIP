"""Headless Stage 7 screen, navigation, Lab, and UI-flow tests."""

from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
import pytest

from algorithms.bfs import bfs
from models.costs import CostPreset
from ui.lab import AlgorithmLabController, LAB_ALGORITHMS
from ui.rendering import edge_visual_state
from ui.screens import (
    AlgorithmLabScreen,
    ChampionshipDashboardScreen,
    MainMenuScreen,
    RacingScreen,
    ScreenID,
    ScreenManager,
    TrackExplorerScreen,
)


@pytest.fixture
def manager() -> ScreenManager:
    pygame.init()
    surface = pygame.display.set_mode((1280, 720))
    result = ScreenManager(surface)
    yield result
    pygame.quit()


def test_all_five_screens_registered_reachable_and_draw(manager: ScreenManager) -> None:
    expected_types = {
        ScreenID.MAIN_MENU: MainMenuScreen,
        ScreenID.TRACK_EXPLORER: TrackExplorerScreen,
        ScreenID.RACING: RacingScreen,
        ScreenID.ALGORITHM_LAB: AlgorithmLabScreen,
        ScreenID.CHAMPIONSHIP: ChampionshipDashboardScreen,
    }
    assert set(manager.screens) == set(ScreenID)
    for screen_id, screen_type in expected_types.items():
        manager.switch(screen_id)
        assert isinstance(manager.current, screen_type)
        manager.draw()


def test_main_menu_keyboard_navigation_and_settings(manager: ScreenManager) -> None:
    menu = manager.screens[ScreenID.MAIN_MENU]
    assert isinstance(menu, MainMenuScreen)
    menu.activate("settings")
    assert menu.settings_open is True
    menu.activate("laps")
    menu.activate("auto_route")
    assert manager.race_laps == 3
    assert manager.auto_route_human is False
    menu.activate("close_settings")
    menu.activate("quick")
    assert manager.current_id is ScreenID.TRACK_EXPLORER

    manager.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert manager.current_id is ScreenID.MAIN_MENU


def test_track_explorer_shows_algorithms_presets_and_selectable_alternative(
    manager: ScreenManager,
) -> None:
    manager.begin_quick_race()
    explorer = manager.current
    assert isinstance(explorer, TrackExplorerScreen)
    assert explorer.bfs_result.found is True
    assert explorer.dfs_result.alternative_paths
    assert set(explorer.preset_routes) == set(CostPreset)
    assert set(explorer.resource_recommendations) == {"dp", "greedy"}
    assert all(
        recommendation.base_route.found
        and recommendation.selection.total_cost <= recommendation.budget.capacity
        for recommendation in explorer.resource_recommendations.values()
    )
    before = explorer.alternative_index
    explorer.activate("alternative")
    assert explorer.alternative_index != before or len(explorer.dfs_result.alternative_paths) == 1
    manager.draw()


def test_racing_screen_displays_clickable_route_choices_and_completes(
    manager: ScreenManager,
) -> None:
    manager.begin_quick_race()
    manager.auto_route_human = True
    manager.start_selected_race()
    racing = manager.current
    assert isinstance(racing, RacingScreen)
    manager.draw()
    assert racing.route_choice_rects

    first_choice = racing.route_choice_rects[0]
    manager.handle_event(
        pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            button=1,
            pos=first_choice.center,
        )
    )
    manager.update(0.1)
    assert manager.race_engine is not None
    assert manager.race_engine.racer(0).current_edge_id is not None

    steps = 0
    while not manager.race_engine.complete and steps < 1200:
        manager.update(0.25)
        steps += 1
    assert manager.race_engine.complete is True
    assert manager.quick_championship.races_completed == 1
    assert manager.race_engine.snapshot().finish_order


def test_dynamic_oil_and_event_state_are_renderable(manager: ScreenManager) -> None:
    manager.begin_quick_race()
    manager.start_selected_race()
    assert manager.race_engine is not None
    manager.race_engine.advance(15.1)
    oil_edge = manager.race_engine.graph.edge(3)
    assert oil_edge.difficulty_modifier > 0
    assert edge_visual_state(oil_edge) == "oil"
    manager.draw()


def test_lab_exposes_all_families_with_real_bounded_production_traces(
    manager: ScreenManager,
) -> None:
    controller = AlgorithmLabController(manager.circuit)
    assert len(LAB_ALGORITHMS) == 12
    assert LAB_ALGORITHMS[0].implementation is bfs
    for index, definition in enumerate(LAB_ALGORITHMS):
        controller.selected_index = index
        controller.reset(recompute=True)
        assert definition.implementation.__module__.split(".")[0] in {
            "algorithms",
            "generation",
            "engine",
        }
        assert 2 <= len(controller.run.frames) <= 242
        assert controller.run.result
    controller.toggle_play()
    controller.update(10.0)
    assert controller.progress[0] <= 9
    controller.reset()
    assert controller.progress[0] == 1


def test_dashboard_uses_all_sorts_top_k_and_race_history(manager: ScreenManager) -> None:
    manager.begin_quick_race()
    manager.start_selected_race()
    assert manager.race_engine is not None
    manager.race_engine.run_until_complete()
    manager.switch(ScreenID.CHAMPIONSHIP)
    dashboard = manager.current
    assert isinstance(dashboard, ChampionshipDashboardScreen)
    championship = manager.active_championship
    assert len(championship.race_history) == 1
    merge = championship.standings("merge").items
    assert merge == championship.standings("quick").items
    assert merge == championship.standings("heap").items
    assert championship.top(len(merge)).items == merge
    manager.draw()


def test_quit_event_stops_application_manager(manager: ScreenManager) -> None:
    manager.handle_event(pygame.event.Event(pygame.QUIT))
    assert manager.running is False
