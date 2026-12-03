"""Five accessible Pygame screens backed by authoritative project services."""

from __future__ import annotations

from enum import Enum

import pygame

from algorithms.bfs import bfs
from algorithms.dfs import analyze_dfs
from algorithms.shortest_paths import a_star, dijkstra
from data.tracks import load_predefined_circuits
from engine.championship import Championship
from engine.resource_planner import (
    PickupBudget,
    PickupRequest,
    recommend_nitro_pickups,
)
from engine.race import RaceEngine
from engine.routing import plan_checkpoint_route
from models.costs import CostModel, CostPreset
from models.graph import EdgeStatus, VertexType
from models.race import RaceCommandType, RaceConfig
from models.resources import DEFAULT_RESOURCE_RULES
from ui.lab import AlgorithmLabController, LAB_ALGORITHMS
from ui.hud import draw_race_panel
from ui.rendering import CAR_COLORS, draw_graph, draw_racers, edge_visual_state
from ui.theme import (
    ACCENT,
    ACCENT_2,
    BACKGROUND,
    BORDER,
    DANGER,
    GOOD,
    MUTED,
    TEXT,
    WARNING,
    Fonts,
    draw_background,
    panel,
    text,
    wrap_lines,
)
from ui.widgets import Button, draw_focus_help


class ScreenID(str, Enum):
    MAIN_MENU = "main_menu"
    TRACK_EXPLORER = "track_explorer"
    RACING = "racing"
    ALGORITHM_LAB = "algorithm_lab"
    CHAMPIONSHIP = "championship"


def _edge_ids_for_path(graph, path: tuple[int, ...]) -> tuple[int, ...]:
    edge_ids: list[int] = []
    for index in range(len(path) - 1):
        edge_id = next(
            (
                arc.edge_id
                for arc in graph.neighbors(path[index])
                if arc.to_id == path[index + 1]
            ),
            None,
        )
        if edge_id is None:
            return ()
        edge_ids.append(edge_id)
    return tuple(edge_ids)


class BaseScreen:
    title = ""

    def __init__(self, manager: ScreenManager) -> None:
        self.manager = manager
        self.buttons: list[Button] = []
        self.focus_index = 0

    def on_enter(self) -> None:
        self.focus_index = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_TAB or event.key == pygame.K_DOWN:
                self._move_focus(1)
            elif event.key == pygame.K_UP:
                self._move_focus(-1)
            elif event.key in {pygame.K_RETURN, pygame.K_SPACE} and self.buttons:
                self.activate(self.buttons[self.focus_index].action)
            elif event.key == pygame.K_ESCAPE:
                self.manager.switch(ScreenID.MAIN_MENU)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, button in enumerate(self.buttons):
                if button.contains(event.pos):
                    self.focus_index = index
                    self.activate(button.action)
                    return

    def _move_focus(self, delta: int) -> None:
        if not self.buttons:
            return
        for _ in range(len(self.buttons)):
            self.focus_index = (self.focus_index + delta) % len(self.buttons)
            if self.buttons[self.focus_index].enabled:
                return

    def activate(self, action: str) -> None:
        del action

    def update(self, seconds: float) -> None:
        del seconds

    def draw(self, surface: pygame.Surface) -> None:
        draw_background(surface)
        text(surface, self.manager.fonts.title, self.title, (20, 14), color=ACCENT)
        text(
            surface,
            self.manager.fonts.small,
            "Smart Racing Championship",
            (surface.get_width() - 20, 24),
            color=MUTED,
            anchor="topright",
        )
        for index, button in enumerate(self.buttons):
            button.draw(
                surface,
                self.manager.fonts.body,
                focused=index == self.focus_index,
            )


class MainMenuScreen(BaseScreen):
    title = "Smart Racing Championship"

    def __init__(self, manager: ScreenManager) -> None:
        super().__init__(manager)
        self.settings_open = False
        self._show_main_buttons()

    def _show_main_buttons(self) -> None:
        center = self.manager.surface.get_width() // 2
        labels = (
            ("Quick Race", "quick"),
            ("Championship", "championship"),
            ("Algorithm Lab", "lab"),
            ("Standings Dashboard", "dashboard"),
            ("Instructions / Settings", "settings"),
            ("Quit", "quit"),
        )
        self.buttons = [
            Button(pygame.Rect(72, 222 + index * 54, 348, 46), label, action)
            for index, (label, action) in enumerate(labels)
        ]
        self.focus_index = 0

    def _show_settings_buttons(self) -> None:
        center = self.manager.surface.get_width() // 2
        self.buttons = [
            Button(pygame.Rect(center - 190, 292, 380, 48), f"Race laps: {self.manager.race_laps}", "laps"),
            Button(pygame.Rect(center - 190, 352, 380, 48), f"Player routing: {'Automatic' if self.manager.auto_route_human else 'Manual choices'}", "auto_route"),
            Button(pygame.Rect(center - 190, 412, 380, 48), "Back to Main Menu", "close_settings"),
        ]
        self.focus_index = 0

    def activate(self, action: str) -> None:
        if action == "quick":
            self.manager.begin_quick_race()
        elif action == "championship":
            self.manager.begin_championship()
        elif action == "lab":
            self.manager.switch(ScreenID.ALGORITHM_LAB)
        elif action == "dashboard":
            self.manager.switch(ScreenID.CHAMPIONSHIP)
        elif action == "settings":
            self.settings_open = True
            self._show_settings_buttons()
        elif action == "laps":
            self.manager.race_laps = 3 if self.manager.race_laps == 2 else 2
            self._show_settings_buttons()
        elif action == "auto_route":
            self.manager.auto_route_human = not self.manager.auto_route_human
            self._show_settings_buttons()
        elif action == "close_settings":
            self.settings_open = False
            self._show_main_buttons()
        elif action == "quit":
            self.manager.running = False

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        if self.settings_open:
            modal = pygame.Rect(surface.get_width() // 2 - 250, 110, 500, 390)
            panel(surface, modal, alternate=True)
            text(surface, self.manager.fonts.heading, "Instructions / Settings", (modal.centerx, 140), color=ACCENT_2, anchor="center")
            instructions = (
                "Explore routes before racing. In manual routing mode, choose numbered roads at each vertex. "
                "N activates nitro, F refuels at an active station, R replans, and P pauses. "
                "Settings apply when the next race is created."
            )
            y = 180
            for line in wrap_lines(self.manager.fonts.body, instructions, modal.width - 50):
                text(surface, self.manager.fonts.body, line, (modal.x + 25, y), color=TEXT)
                y += 25
            for index, button in enumerate(self.buttons):
                button.draw(
                    surface,
                    self.manager.fonts.body,
                    focused=index == self.focus_index,
                )
            return
        circuit = self.manager.circuit
        text(surface, self.manager.fonts.big, "NIGHT CIRCUIT", (72, 88), color=ACCENT)
        text(surface, self.manager.fonts.heading, "SMART RACING CHAMPIONSHIP", (76, 148), color=TEXT)
        text(surface, self.manager.fonts.body, "Plan the route. Read the race. Beat the clock.", (76, 182), color=MUTED)
        preview = pygame.Rect(460, 206, 790, 324)
        panel(surface, preview, alternate=True)
        text(surface, self.manager.fonts.heading, circuit.name.upper(), (preview.x + 18, preview.y + 10), color=ACCENT_2)
        map_rect = pygame.Rect(preview.x + 12, preview.y + 48, preview.width - 24, preview.height - 58)
        draw_graph(surface, circuit.graph, map_rect, self.manager.fonts.small, legend=False)
        stats = (
            (f"{len(circuit.graph.vertices())} NODES", ACCENT_2),
            (f"{len(circuit.graph.edges())} ROADS", TEXT),
            (f"{len(circuit.graph.checkpoints())} CHECKPOINTS", ACCENT),
            (f"{len(self.manager.circuits)} CIRCUITS", GOOD),
        )
        chip_x = 462
        for label, color in stats:
            chip_width = self.manager.fonts.body.size(label)[0] + 28
            chip = pygame.Rect(chip_x, 558, chip_width, 42)
            pygame.draw.rect(surface, (18, 31, 51), chip, border_radius=10)
            pygame.draw.rect(surface, BORDER, chip, 1, border_radius=10)
            text(surface, self.manager.fonts.body, label, chip.center, color=color, anchor="center")
            chip_x += chip_width + 10
        draw_focus_help(surface, self.manager.fonts.small, "Arrows and Tab navigate; Enter activates; Escape returns; mouse supported")


class TrackExplorerScreen(BaseScreen):
    title = "Track Explorer / Route Planner"

    def __init__(self, manager: ScreenManager) -> None:
        super().__init__(manager)
        width = manager.surface.get_width()
        self.graph_rect = pygame.Rect(20, 76, int(width * 0.64), manager.surface.get_height() - 136)
        side_x = self.graph_rect.right + 16
        side_w = width - side_x - 20
        half = (side_w - 8) // 2
        self.buttons = [
            Button(pygame.Rect(side_x, 548, half, 32), "< Circuit", "circuit_prev"),
            Button(pygame.Rect(side_x + half + 8, 548, half, 32), "Circuit >", "circuit_next"),
            Button(pygame.Rect(side_x, 586, side_w, 32), "Next Alternative [A]", "alternative"),
            Button(pygame.Rect(side_x, 624, side_w, 32), "Start Race", "start"),
            Button(pygame.Rect(side_x, 662, half, 32), "Algorithm Lab", "lab"),
            Button(pygame.Rect(side_x + half + 8, 662, half, 32), "Main Menu", "menu"),
        ]
        self.preset = CostPreset.BALANCED
        self.source_id = 0
        self.target_id = 11
        self.message = "Click vertices to choose source then destination."
        self._selecting_source = True
        self.alternative_index = 0
        self._view = None
        self._refresh()

    def on_enter(self) -> None:
        super().on_enter()
        circuit = self.manager.circuit
        self.source_id = circuit.start_vertex_id
        self.target_id = circuit.finish_vertex_id
        self._refresh()

    def _refresh(self) -> None:
        circuit = self.manager.circuit
        graph = circuit.graph
        self.bfs_result = bfs(graph, self.source_id, self.target_id)
        self.dfs_result = analyze_dfs(
            graph,
            self.source_id,
            self.target_id,
            max_alternatives=5,
        )
        model = CostModel.from_preset(self.preset)
        self.dijkstra_result = dijkstra(graph, self.source_id, self.target_id, model)
        self.astar_result = a_star(graph, self.source_id, self.target_id, model)
        checkpoints = tuple(vertex.id for vertex in graph.checkpoints())
        self.preset_routes = {
            preset: plan_checkpoint_route(
                graph,
                circuit.start_vertex_id,
                checkpoints,
                circuit.finish_vertex_id,
                CostModel.from_preset(preset),
            )
            for preset in CostPreset
        }
        pickup_requests = tuple(
            PickupRequest(vertex.id, benefit=10)
            for vertex in graph.vertices()
            if vertex.type is VertexType.NITRO_PICKUP
        )
        pickup_budget = PickupBudget(capacity=300)
        self.resource_recommendations = {
            method: recommend_nitro_pickups(
                graph,
                circuit.start_vertex_id,
                checkpoints,
                circuit.finish_vertex_id,
                pickup_requests,
                pickup_budget,
                CostModel.from_preset(CostPreset.BALANCED),
                starting_fuel=DEFAULT_RESOURCE_RULES.fuel_capacity,
                starting_nitro_charges=0,
                method=method,
            )
            for method in ("dp", "greedy")
        }
        if self.dfs_result.alternative_paths:
            self.alternative_index %= len(self.dfs_result.alternative_paths)
        else:
            self.alternative_index = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.manager.select_circuit(-1)
                self.on_enter()
                return
            if event.key == pygame.K_RIGHT:
                self.manager.select_circuit(1)
                self.on_enter()
                return
            if event.key == pygame.K_p:
                presets = tuple(CostPreset)
                self.preset = presets[(presets.index(self.preset) + 1) % len(presets)]
                self._refresh()
                return
            if event.key == pygame.K_a:
                self.activate("alternative")
                return
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self._view is not None
            and self.graph_rect.collidepoint(event.pos)
        ):
            vertex_id = self._view.closest_vertex(event.pos)
            if vertex_id is not None:
                if self._selecting_source:
                    self.source_id = vertex_id
                    self.message = f"Source vertex {vertex_id}; now choose destination."
                else:
                    self.target_id = vertex_id
                    self.message = f"Route {self.source_id} to {vertex_id} updated."
                self._selecting_source = not self._selecting_source
                self._refresh()
                return
        super().handle_event(event)

    def activate(self, action: str) -> None:
        if action == "alternative":
            if self.dfs_result.alternative_paths:
                self.alternative_index = (
                    self.alternative_index + 1
                ) % len(self.dfs_result.alternative_paths)
                self.message = (
                    f"Alternative {self.alternative_index + 1}/"
                    f"{len(self.dfs_result.alternative_paths)} selected."
                )
        elif action == "start":
            self.manager.start_selected_race()
        elif action == "circuit_prev":
            self.manager.select_circuit(-1)
            self.on_enter()
        elif action == "circuit_next":
            self.manager.select_circuit(1)
            self.on_enter()
        elif action == "lab":
            self.manager.switch(ScreenID.ALGORITHM_LAB)
        elif action == "menu":
            self.manager.switch(ScreenID.MAIN_MENU)

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        circuit = self.manager.circuit
        alternative_path = (
            self.dfs_result.alternative_paths[self.alternative_index]
            if self.dfs_result.alternative_paths
            else ()
        )
        alternative_edges = _edge_ids_for_path(circuit.graph, alternative_path)
        panel(surface, self.graph_rect)
        self._view = draw_graph(
            surface,
            circuit.graph,
            self.graph_rect,
            self.manager.fonts.small,
            highlighted_edges=self.preset_routes[self.preset].edge_ids,
            secondary_edges=alternative_edges,
            highlighted_vertices=self.bfs_result.reachable_vertices,
        )
        selected_route = self.preset_routes[self.preset]
        for edge_id in selected_route.edge_ids:
            points = self._view.edge_path(edge_id)
            for first, second in zip(points, points[1:]):
                pygame.draw.line(surface, (255, 184, 28), first, second, 4)
        bfs_edges = _edge_ids_for_path(circuit.graph, self.bfs_result.path)
        for edge_id in bfs_edges:
            points = self._view.edge_path(edge_id)
            for first, second in zip(points, points[1:]):
                pygame.draw.line(surface, (34, 211, 238), first, second, 2)
        route_nodes = [circuit.graph.vertex(vertex_id) for vertex_id in selected_route.path]
        route_checkpoints = ["S" if node.type is VertexType.START else "F" if node.type is VertexType.FINISH else f"C{node.checkpoint_order}" for node in route_nodes if node.type in (VertexType.START, VertexType.FINISH, VertexType.CHECKPOINT)]
        route_label = "ORDERED: " + " > ".join(route_checkpoints)
        route_badge = pygame.Rect(self.graph_rect.x + 12, self.graph_rect.y + 12, self.manager.fonts.small.size(route_label)[0] + 18, 26)
        pygame.draw.rect(surface, (8, 12, 22), route_badge, border_radius=8)
        pygame.draw.rect(surface, ACCENT, route_badge, 1, border_radius=8)
        text(surface, self.manager.fonts.small, route_label, (route_badge.x + 9, route_badge.centery), color=ACCENT, anchor="midleft")
        side = pygame.Rect(self.graph_rect.right + 16, 76, surface.get_width() - self.graph_rect.right - 36, 462)
        panel(surface, side, alternate=True)
        x, y = side.x + 14, side.y + 12
        text(surface, self.manager.fonts.heading, circuit.name, (x, y), color=ACCENT_2)
        y += 34
        text(surface, self.manager.fonts.small, f"Circuit Left/Right • preset P: {self.preset.value.title()}", (x, y), color=MUTED)
        y += 26
        text(surface, self.manager.fonts.body, f"Source {self.source_id}  to  Target {self.target_id}", (x, y))
        y += 28
        text(surface, self.manager.fonts.small, f"BFS reachable: {len(self.bfs_result.reachable_vertices)}; min-edge path: {len(self.bfs_result.path) - 1 if self.bfs_result.path else 'unreachable'}", (x, y))
        reachable_checkpoints = [vertex for vertex in circuit.graph.checkpoints() if vertex.id in set(self.bfs_result.reachable_vertices)]
        reachable_label = "Reachable CP: " + " ".join(f"C{vertex.checkpoint_order}" for vertex in reachable_checkpoints)
        text(surface, self.manager.fonts.small, _fit(self.manager.fonts.small, reachable_label, side.width - 28), (x, y + 20), color=ACCENT_2)
        y += 43
        text(surface, self.manager.fonts.small, f"DFS cycle={self.dfs_result.has_cycle}; alt paths={len(self.dfs_result.alternative_paths)}; dead ends={len(self.dfs_result.dead_ends)}", (x, y))
        y += 28
        if alternative_path:
            alternative_cost = sum(
                CostModel.from_preset(self.preset).edge_cost(circuit.graph.edge(edge_id))
                for edge_id in alternative_edges
            )
            text(surface, self.manager.fonts.small, f"Alt {self.alternative_index + 1}: {alternative_path}", (x, y), color=ACCENT_2)
            y += 21
            text(surface, self.manager.fonts.small, f"Alt exact scalar cost: {alternative_cost:.5f}", (x, y), color=ACCENT_2)
            y += 24
        if self.dijkstra_result.found:
            text(surface, self.manager.fonts.small, f"Dijkstra: D={self.dijkstra_result.distance:.1f} T={self.dijkstra_result.estimated_time:.2f}", (x, y), color=ACCENT)
            y += 20
            text(surface, self.manager.fonts.small, f"Fuel={self.dijkstra_result.fuel:.2f} exact scalar={self.dijkstra_result.scalar_cost:.5f}", (x, y), color=ACCENT)
            y += 22
            text(surface, self.manager.fonts.small, f"A*: cost={self.astar_result.scalar_cost:.5f}; expanded={self.astar_result.counters.expanded_vertices}", (x, y))
        else:
            text(surface, self.manager.fonts.small, "Destination unreachable", (x, y), color=DANGER)
        y += 32
        text(surface, self.manager.fonts.body, "Ordered checkpoint routes (same cost)", (x, y), color=ACCENT)
        y += 26
        for preset, route in self.preset_routes.items():
            value = "unreachable" if not route.found else f"D {route.distance:.0f} • T {route.estimated_time:.1f} • F {route.fuel:.1f} • C {route.scalar_cost:.4f}"
            color = ACCENT if preset is self.preset else TEXT
            text(surface, self.manager.fonts.small, f"{preset.value.title():8} {value}", (x, y), color=color)
            y += 22
        recommendation_parts = []
        for method, recommendation in self.resource_recommendations.items():
            selected = ",".join(
                str(item.id) for item in recommendation.selection.selected_items
            ) or "none"
            state = "feasible" if recommendation.accepted else "rejected"
            recommendation_parts.append(
                f"{method.upper()} {selected}/{recommendation.selection.total_benefit} {state}"
            )
        text(
            surface,
            self.manager.fonts.small,
            "Pickups: " + " | ".join(recommendation_parts),
            (x, y),
            color=GOOD,
        )
        y += 25
        for line in wrap_lines(self.manager.fonts.small, self.message, side.width - 28)[:1]:
            text(surface, self.manager.fonts.small, line, (x, y), color=MUTED)
            y += 20
        draw_focus_help(surface, self.manager.fonts.small, "Mouse: source/destination • A alternative • P preset • Left/Right circuit • Tab/Enter actions")


class RacingScreen(BaseScreen):
    title = "Racing Screen"

    def __init__(self, manager: ScreenManager) -> None:
        super().__init__(manager)
        width, height = manager.surface.get_size()
        self.graph_rect = pygame.Rect(20, 76, int(width * 0.72), height - 132)
        x = self.graph_rect.right + 14
        w = width - x - 20
        self.buttons = [
            Button(pygame.Rect(x, 520, w, 36), "Nitro [N]", "nitro"),
            Button(pygame.Rect(x, 562, w, 36), "Replan [R]", "replan"),
            Button(pygame.Rect(x, 604, w, 36), "Refuel 40 [F]", "refuel"),
            Button(pygame.Rect(x, 646, w, 36), "Results", "results", False),
        ]
        self.paused = False
        self.feedback = "Number keys choose an outgoing road at a vertex."
        self.route_choice_rects: list[pygame.Rect] = []

    def on_enter(self) -> None:
        super().on_enter()
        self.paused = False
        self.feedback = "Race running. N nitro • R replan • F refuel • 1-9 route edge."

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, rect in enumerate(self.route_choice_rects):
                if rect.collidepoint(event.pos):
                    self._choose_edge(index)
                    return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                self.paused = not self.paused
                self.feedback = "Paused" if self.paused else "Resumed"
                return
            if event.key == pygame.K_n:
                self.activate("nitro")
                return
            if event.key == pygame.K_r:
                self.activate("replan")
                return
            if event.key == pygame.K_f:
                self.activate("refuel")
                return
            if pygame.K_1 <= event.key <= pygame.K_9:
                self._choose_edge(event.key - pygame.K_1)
                return
        super().handle_event(event)

    def _choose_edge(self, index: int) -> None:
        engine = self.manager.race_engine
        if engine is None:
            return
        player = engine.racer(0)
        if player.current_edge_id is not None:
            self.feedback = "Route choices are available only at vertices."
            return
        arcs = engine.graph.neighbors(player.current_vertex_id)
        if index >= len(arcs):
            self.feedback = "No outgoing road for that number."
            return
        engine.submit_command(0, RaceCommandType.SET_ROUTE, edge_ids=(arcs[index].edge_id,))
        self.feedback = f"Queued road {arcs[index].edge_id} toward vertex {arcs[index].to_id}."

    def activate(self, action: str) -> None:
        engine = self.manager.race_engine
        if action == "results":
            self.manager.switch(ScreenID.CHAMPIONSHIP)
            return
        if engine is None or engine.complete:
            return
        if action == "nitro":
            engine.submit_command(0, RaceCommandType.ACTIVATE_NITRO)
            self.feedback = "Nitro command queued."
        elif action == "replan":
            engine.submit_command(0, RaceCommandType.REPLAN)
            self.feedback = "Route recalculation queued."
        elif action == "refuel":
            engine.submit_command(0, RaceCommandType.REFUEL, fuel_amount=40.0)
            self.feedback = "Refuel command queued (valid only at an active station)."

    def update(self, seconds: float) -> None:
        engine = self.manager.race_engine
        if engine is None or self.paused or engine.complete:
            return
        snapshot = engine.advance(min(seconds, 0.25))
        if snapshot.complete:
            self.manager.record_current_race()
            self.buttons[-1].enabled = True
            self.feedback = "Race complete. Open Results."
        else:
            player = engine.racer(0)
            if player.last_command_error:
                self.feedback = player.last_command_error

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        engine = self.manager.race_engine
        if engine is None:
            text(surface, self.manager.fonts.heading, "No race loaded", (40, 100), color=DANGER)
            return
        snapshot = engine.snapshot()
        panel(surface, self.graph_rect)
        view = draw_graph(surface, engine.graph, self.graph_rect, self.manager.fonts.small)
        draw_racers(surface, engine.graph, view, snapshot.racers)
        player_state = engine.racer(0)
        self.route_choice_rects = []
        if player_state.current_edge_id is None and not player_state.finished and not player_state.dnf:
            arcs = engine.graph.neighbors(player_state.current_vertex_id)
            choice_panel = pygame.Rect(self.graph_rect.x + 10, self.graph_rect.y + 10, 370, 34 + min(5, len(arcs)) * 25)
            pygame.draw.rect(surface, (9, 15, 27), choice_panel, border_radius=8)
            text(surface, self.manager.fonts.small, "Outgoing route choices (click or number)", (choice_panel.x + 9, choice_panel.y + 7), color=ACCENT)
            for index, arc in enumerate(arcs[:5]):
                edge = engine.graph.edge(arc.edge_id)
                row = pygame.Rect(choice_panel.x + 6, choice_panel.y + 29 + index * 25, choice_panel.width - 12, 23)
                self.route_choice_rects.append(row)
                pygame.draw.rect(surface, (31, 45, 68), row, border_radius=4)
                state = edge_visual_state(edge)
                shortcut = " shortcut" if edge.is_shortcut else ""
                cost = engine.cost_model.edge_cost(edge)
                text(
                    surface,
                    self.manager.fonts.small,
                    f"{index + 1}: edge {edge.id} to vertex {arc.to_id} • {state}{shortcut} • cost {cost:.4f}",
                    (row.x + 5, row.y + 3),
                )
        draw_race_panel(
            surface,
            self.manager.fonts,
            pygame.Rect(self.graph_rect.right + 14, 76, surface.get_width() - self.graph_rect.right - 34, 438),
            engine,
            snapshot,
            self.manager.circuit,
            self.feedback,
        )
        draw_focus_help(surface, self.manager.fonts.small, "P pause • N nitro • R replan • F refuel • 1-9 choose road at junctions")


def _fit(font: pygame.font.Font, value: str, width: int) -> str:
    """Shorten text with '...' so it never runs outside its panel."""
    if font.size(value)[0] <= width:
        return value
    while value and font.size(value + "...")[0] > width:
        value = value[:-1]
    return value + "..."


class AlgorithmLabScreen(BaseScreen):
    title = "Algorithm Lab / Visualization"

    def __init__(self, manager: ScreenManager) -> None:
        super().__init__(manager)
        self.controller = AlgorithmLabController(manager.circuit)
        self._view = None
        width, height = manager.surface.get_size()
        self.graph_rect = pygame.Rect(320, 86, width - 340, height - 188)
        self.map_rect = pygame.Rect(
            self.graph_rect.x, self.graph_rect.y, self.graph_rect.width, self.graph_rect.height - 120
        )
        self.buttons = [
            Button(pygame.Rect(320, height - 88, 145, 38), "Play/Pause", "play"),
            Button(pygame.Rect(475, height - 88, 110, 38), "Step", "step"),
            Button(pygame.Rect(595, height - 88, 110, 38), "Reset", "reset"),
            Button(pygame.Rect(715, height - 88, 110, 38), "Slower", "slower"),
            Button(pygame.Rect(835, height - 88, 110, 38), "Faster", "faster"),
            Button(pygame.Rect(955, height - 88, 145, 38), "Main Menu", "menu"),
        ]

    def on_enter(self) -> None:
        super().on_enter()
        if self.controller.circuit is not self.manager.circuit:
            self.controller = AlgorithmLabController(self.manager.circuit)

    def handle_event(self, event: pygame.event.Event) -> None:
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self._view is not None
            and self.map_rect.collidepoint(event.pos)
            and self.controller.run.traced
        ):
            vertex_id = self._view.closest_vertex(event.pos)
            if vertex_id is not None:
                self.controller.pick_vertex(vertex_id)
                return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.controller.select(-1)
                return
            if event.key == pygame.K_RIGHT:
                self.controller.select(1)
                return
            if event.key == pygame.K_SPACE:
                self.controller.toggle_play()
                return
            if event.key == pygame.K_PERIOD:
                self.controller.step()
                return
            if event.key == pygame.K_BACKSPACE:
                self.controller.reset()
                return
            if event.key in {pygame.K_EQUALS, pygame.K_PLUS}:
                self.controller.change_speed(True)
                return
            if event.key == pygame.K_MINUS:
                self.controller.change_speed(False)
                return
        super().handle_event(event)

    def activate(self, action: str) -> None:
        if action == "play":
            self.controller.toggle_play()
        elif action == "step":
            self.controller.step()
        elif action == "reset":
            self.controller.reset()
        elif action == "slower":
            self.controller.change_speed(False)
        elif action == "faster":
            self.controller.change_speed(True)
        elif action == "menu":
            self.manager.switch(ScreenID.MAIN_MENU)

    def update(self, seconds: float) -> None:
        self.controller.update(seconds)

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        fonts = self.manager.fonts
        left = pygame.Rect(20, 76, 280, surface.get_height() - 126)
        panel(surface, left, alternate=True)
        y = 88
        current_group = ""
        for index, algorithm in enumerate(LAB_ALGORITHMS):
            if algorithm.group != current_group:
                current_group = algorithm.group
                text(surface, fonts.small, current_group, (32, y), color=ACCENT)
                y += 20
            selected = index == self.controller.selected_index
            if selected:
                pygame.draw.rect(surface, (30, 48, 78), (28, y - 3, 264, 21), border_radius=6)
                pygame.draw.rect(surface, ACCENT_2, (28, y - 3, 3, 21), border_radius=2)
            text(surface, fonts.small, algorithm.name, (42, y), color=TEXT if selected else MUTED)
            y += 21
        panel(surface, self.graph_rect)
        run = self.controller.run
        state = self.controller.frame_state()
        self._view = None
        if run.show_map and run.traced:
            highlighted = (
                run.highlighted_edges
                if state.final
                else ((state.current_edge,) if state.current_edge is not None else ())
            )
            self._view = draw_graph(
                surface,
                self.controller.circuit.graph,
                self.map_rect,
                fonts.small,
                highlighted_edges=highlighted,
                secondary_edges=state.explored_edges,
                vertex_marks=state.marks,
                legend=False,
            )
            self._draw_trace_tags(surface)
            self._draw_state_key(surface)
        elif run.show_map:
            draw_graph(
                surface,
                self.controller.circuit.graph,
                self.map_rect,
                fonts.small,
                highlighted_edges=run.highlighted_edges,
                highlighted_vertices=run.highlighted_vertices,
                legend=False,
            )
        else:
            self._draw_data_panel(surface, run)
        self._draw_overlay(surface, run, state)
        draw_focus_help(surface, fonts.small, "Left/Right algorithm • Space play/pause • . step • Backspace reset • +/- speed • click two vertices to pick source/target • Esc menu")

    def _draw_trace_tags(self, surface: pygame.Surface) -> None:
        fonts = self.manager.fonts
        used_same = self.controller.source_id == self.controller.target_id
        for vertex_id, label, color, drop in (
            (self.controller.source_id, "SOURCE", GOOD, 20),
            (self.controller.target_id, "TARGET", ACCENT, 40 if used_same else 20),
        ):
            point = self._view.point(vertex_id)
            width = fonts.small.size(label)[0] + 14
            pill = pygame.Rect(0, 0, width, 17)
            pill.midtop = (int(point.x), int(point.y) + drop)
            pygame.draw.rect(surface, (8, 12, 22), pill, border_radius=8)
            pygame.draw.rect(surface, color, pill, 1, border_radius=8)
            text(surface, fonts.small, label, pill.center, color=color, anchor="center")

    def _draw_state_key(self, surface: pygame.Surface) -> None:
        fonts = self.manager.fonts
        x = self.map_rect.x + 18
        y = self.map_rect.y + 20
        for label, color, width in (
            ("Frontier (waiting)", ACCENT, 3),
            ("Expanded (done)", GOOD, 2),
            ("Current", TEXT, 3),
        ):
            pygame.draw.circle(surface, color, (x + 8, y), 8, width)
            rect = text(surface, fonts.small, label, (x + 22, y), color=TEXT, anchor="midleft")
            x = rect.right + 22
        text(
            surface,
            fonts.small,
            self.controller.pick_message,
            (self.map_rect.right - 16, y),
            color=MUTED,
            anchor="midright",
        )

    def _draw_data_panel(self, surface: pygame.Surface, run) -> None:
        fonts = self.manager.fonts
        area = pygame.Rect(
            self.graph_rect.x + 18, self.graph_rect.y + 14,
            self.graph_rect.width - 36, self.map_rect.height - 20,
        )
        y = area.y
        text(surface, fonts.small, "INPUT DATA", (area.x, y), color=MUTED)
        y += 21
        for line in self.controller.input_summary():
            text(surface, fonts.small, _fit(fonts.small, line, area.width - 12), (area.x + 6, y), color=TEXT)
            y += 19
        y += 3
        chart = pygame.Rect(area.x, y, area.width, 105)
        pygame.draw.rect(surface, (11, 18, 31), chart, border_radius=8)
        pygame.draw.rect(surface, BORDER, chart, 1, border_radius=8)
        self._draw_algorithm_data(surface, chart, run)
        y = chart.bottom + 8
        text(surface, fonts.small, "STEP LOG (production trace)", (area.x, y), color=MUTED)
        y += 21
        row = 22
        visible = max(1, (area.bottom - y) // row)
        current = self.controller.frame_index
        total = len(run.frames)
        first = max(0, min(current - visible + 3, total - visible))
        for index in range(first, min(total, first + visible)):
            box = pygame.Rect(area.x, y, area.width, row - 2)
            if index == current:
                pygame.draw.rect(surface, (30, 48, 78), box, border_radius=6)
                pygame.draw.rect(surface, ACCENT, (box.x, box.y + 2, 3, box.height - 4), border_radius=2)
                color = TEXT
            elif index < current:
                color = MUTED
            else:
                color = (84, 100, 126)
            line = _fit(fonts.mono, f"{index + 1:>3}   {run.frames[index]}", area.width - 24)
            text(surface, fonts.mono, line, (box.x + 12, box.centery), color=color, anchor="midleft")
            y += row

    def _draw_algorithm_data(self, surface: pygame.Surface, rect: pygame.Rect, run) -> None:
        fonts = self.manager.fonts
        idx = min(self.controller.frame_index, len(run.steps) - 1)
        step = run.steps[idx] if run.steps else None
        title = ("DP TABLE" if self.controller.selected_index == 4 else
                 "ITEM SELECTION" if self.controller.selected_index == 5 else
                 "EVENT MIN-HEAP" if self.controller.selected_index == 8 else
                 "ARRAY PROCESS" )
        text(surface, fonts.small, title, (rect.x + 10, rect.y + 5), color=ACCENT_2)
        if self.controller.selected_index == 4:
            items = self.controller._items()
            cell_w = (rect.width - 58) / 11
            cell_h = 17
            values = {(0, budget): 0 for budget in range(11)}
            for trace_step in run.steps[:idx + 1]:
                if trace_step.algorithm == "knapsack_dp" and trace_step.action in ("take", "exclude"):
                    row = next((number + 1 for number, item in enumerate(items) if item.id == trace_step.vertex_id), 0)
                    values[(row, trace_step.neighbor_id)] = int(trace_step.value or 0)
            current_cell = None
            if step is not None and step.algorithm == "knapsack_dp" and step.action in ("take", "exclude"):
                current_cell = (next((number + 1 for number, item in enumerate(items) if item.id == step.vertex_id), 0), step.neighbor_id)
            for budget in range(11):
                text(surface, fonts.small, str(budget), (rect.x + 51 + budget * cell_w, rect.y + 24), color=MUTED, anchor="center")
            for row in range(1, 5):
                text(surface, fonts.small, f"I{row}", (rect.x + 16, rect.y + 39 + (row - 1) * cell_h), color=TEXT, anchor="midleft")
                for budget in range(11):
                    cell = pygame.Rect(int(rect.x + 38 + budget * cell_w), rect.y + 32 + (row - 1) * cell_h, max(18, int(cell_w - 2)), cell_h)
                    fill = (84, 59, 12) if current_cell == (row, budget) else (24, 38, 58)
                    pygame.draw.rect(surface, fill, cell, border_radius=3)
                    pygame.draw.rect(surface, ACCENT if current_cell == (row, budget) else BORDER, cell, 1, border_radius=3)
                    text(surface, fonts.small, str(values.get((row, budget), "-")), cell.center, color=TEXT, anchor="center")
        elif self.controller.selected_index == 5:
            chosen = set(step.frontier) if step is not None else set()
            items = self.controller._items()
            for index, item in enumerate(items):
                y = rect.y + 32 + index * 17
                track = pygame.Rect(rect.x + 74, y, rect.width - 230, 12)
                pygame.draw.rect(surface, (26, 39, 58), track, border_radius=5)
                fill_w = int(track.width * item.benefit / 30)
                pygame.draw.rect(surface, ACCENT if step and step.vertex_id == item.id else (34, 211, 238) if item.id in chosen else (67, 86, 112), pygame.Rect(track.x, track.y, fill_w, track.height), border_radius=5)
                text(surface, fonts.small, item.label or str(item.id), (rect.x + 12, y - 2), color=TEXT)
                text(surface, fonts.small, f"cost {item.cost}  benefit {item.benefit}", (track.right + 10, y - 2), color=MUTED)
        elif self.controller.selected_index == 8:
            event_name = {1: "OIL", 2: "BLOCK", 3: "NITRO"}
            heap_ids = step.frontier if step is not None else ()
            if not heap_ids:
                text(surface, fonts.body, "Heap is empty", (rect.centerx, rect.centery + 5), color=MUTED, anchor="center")
            else:
                centers = [(rect.centerx, rect.y + 42), (rect.centerx - 140, rect.y + 78), (rect.centerx + 140, rect.y + 78)]
                for index, event_id in enumerate(heap_ids):
                    center = centers[index]
                    if index:
                        pygame.draw.line(surface, BORDER, centers[0], center, 2)
                    color = ACCENT if step and event_id == step.vertex_id else ACCENT_2
                    pygame.draw.circle(surface, (20, 34, 52), center, 20)
                    pygame.draw.circle(surface, color, center, 20, 2)
                    text(surface, fonts.small, f"{event_name.get(event_id, 'EV')} {event_id}", center, color=TEXT, anchor="center")
        else:
            standings = self.controller._standings()
            by_id = {standing.racer_id: standing for standing in standings}
            order = list(step.frontier) if step is not None and step.frontier else [item.racer_id for item in standings]
            if self.controller.selected_index == 11 and step is not None and step.action in ("sift_swap", "extract_max"):
                active_indices = {step.vertex_id, step.neighbor_id}
            elif step is not None and step.algorithm == "quick_sort" and step.action.startswith("partition["):
                bounds = step.action.removeprefix("partition[").removesuffix("]").split(":")
                low, high = (int(value) for value in bounds)
                active_indices = set(range(low, high + 1))
            else:
                active_indices = set()
            max_points = max((standing.points for standing in standings), default=1)
            slot_w = (rect.width - 34) / max(1, len(order))
            base_y = rect.bottom - 27
            for position, racer_id in enumerate(order):
                standing = by_id.get(racer_id)
                if standing is None:
                    continue
                height = max(8, int(56 * standing.points / max_points))
                bar = pygame.Rect(int(rect.x + 17 + position * slot_w), base_y - height, max(18, int(slot_w - 10)), height)
                active = position in active_indices
                pygame.draw.rect(surface, ACCENT if active else (34, 211, 238), bar, border_radius=4)
                text(surface, fonts.small, f"R{racer_id}", (bar.centerx, base_y + 2), color=TEXT, anchor="midtop")
                text(surface, fonts.small, str(standing.points), (bar.centerx, bar.y - 1), color=MUTED, anchor="midbottom")

    def _draw_overlay(self, surface: pygame.Surface, run, state) -> None:
        fonts = self.manager.fonts
        overlay = pygame.Rect(self.graph_rect.x + 12, self.graph_rect.bottom - 114, self.graph_rect.width - 24, 104)
        pygame.draw.rect(surface, (8, 13, 24), overlay, border_radius=10)
        pygame.draw.rect(surface, BORDER, overlay, 1, border_radius=10)
        selected = self.controller.selected
        frame, total = self.controller.progress
        inner = overlay.width - 28
        text(surface, fonts.heading, selected.name, (overlay.x + 14, overlay.y + 8), color=ACCENT_2)
        text(
            surface,
            fonts.small,
            f"{selected.group}  •  step {frame}/{total}  •  speed {self.controller.speed:g}x",
            (overlay.right - 14, overlay.y + 14),
            color=MUTED,
            anchor="topright",
        )
        text(surface, fonts.body, _fit(fonts.body, state.description, inner), (overlay.x + 14, overlay.y + 38), color=TEXT)
        counters = "  ".join(f"{name} {value}" for name, value in run.counters)
        if run.traced:
            live = "  ".join(f"{name} {value}" for name, value in state.live)
            text(surface, fonts.small, f"SO FAR   {live}", (overlay.x + 14, overlay.y + 63), color=ACCENT)
            text(surface, fonts.small, _fit(fonts.small, f"Production: {counters}", inner), (overlay.x + 14, overlay.y + 82), color=MUTED)
            text(surface, fonts.small, _fit(fonts.small, f"Result: {run.result}", inner), (overlay.x + 14, overlay.y + 99), color=GOOD)
        else:
            text(surface, fonts.small, _fit(fonts.small, f"Counters: {counters or 'n/a'}", inner), (overlay.x + 14, overlay.y + 63), color=MUTED)
            text(surface, fonts.small, _fit(fonts.small, f"Result: {run.result}", inner), (overlay.x + 14, overlay.y + 83), color=GOOD)


class ChampionshipDashboardScreen(BaseScreen):
    title = "Championship Dashboard"

    def __init__(self, manager: ScreenManager) -> None:
        super().__init__(manager)
        width, height = manager.surface.get_size()
        self.method = "merge"
        self.top_count = 3
        self.race_index = 0
        y = height - 76
        self.buttons = [
            Button(pygame.Rect(18, y, 128, 36), "Merge", "merge"),
            Button(pygame.Rect(152, y, 128, 36), "Quick", "quick"),
            Button(pygame.Rect(286, y, 128, 36), "Heap", "heap"),
            Button(pygame.Rect(420, y, 92, 36), "Top -", "top_less"),
            Button(pygame.Rect(518, y, 92, 36), "Top +", "top_more"),
            Button(pygame.Rect(616, y, 92, 36), "Race <", "race_less"),
            Button(pygame.Rect(714, y, 92, 36), "Race >", "race_more"),
            Button(pygame.Rect(812, y, 174, 36), "Next Race", "next"),
            Button(pygame.Rect(width - 176, y, 158, 36), "Main Menu", "menu"),
        ]

    def on_enter(self) -> None:
        super().on_enter()
        self.manager.record_current_race()
        championship = self.manager.active_championship
        can_continue = (
            self.manager.championship_mode
            and championship.races_completed < championship.expected_races
            and championship.races_completed > 0
        )
        next_button = next(button for button in self.buttons if button.action == "next")
        next_button.enabled = can_continue
        if championship.race_history:
            self.race_index = min(self.race_index, len(championship.race_history) - 1)
        else:
            self.race_index = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in {pygame.K_LEFTBRACKET, pygame.K_LEFT}:
                self.activate("race_less")
                return
            if event.key in {pygame.K_RIGHTBRACKET, pygame.K_RIGHT}:
                self.activate("race_more")
                return
        super().handle_event(event)

    def activate(self, action: str) -> None:
        if action in {"merge", "quick", "heap"}:
            self.method = action
        elif action == "top_less":
            self.top_count = max(0, self.top_count - 1)
        elif action == "top_more":
            count = len(self.manager.active_championship.standings().items)
            self.top_count = min(count, self.top_count + 1)
        elif action == "race_less":
            self.race_index = max(0, self.race_index - 1)
        elif action == "race_more":
            self.race_index = min(
                max(0, len(self.manager.active_championship.race_history) - 1),
                self.race_index + 1,
            )
        elif action == "next" and next(
            button for button in self.buttons if button.action == "next"
        ).enabled:
            self.manager.start_next_championship_race()
        elif action == "menu":
            self.manager.switch(ScreenID.MAIN_MENU)

    def draw(self, surface: pygame.Surface) -> None:
        super().draw(surface)
        championship = self.manager.active_championship
        records = championship.standings(self.method)
        standings = records.items
        champion = championship.champion() if championship.complete else None
        chips = (f"RACES {championship.races_completed}/{championship.expected_races}", f"CHAMPION {champion.racer_name}" if champion else f"SORT {self.method.upper()}", f"COMPARISONS {records.comparisons}", f"TOP K {min(self.top_count, len(standings))}")
        chip_x = 24
        for label in chips:
            chip = pygame.Rect(chip_x, 76, self.manager.fonts.small.size(label)[0] + 20, 26)
            pygame.draw.rect(surface, (18, 31, 51), chip, border_radius=8)
            pygame.draw.rect(surface, BORDER, chip, 1, border_radius=8)
            text(surface, self.manager.fonts.small, label, chip.center, color=ACCENT_2 if not label.startswith("CHAMPION") else GOOD, anchor="center")
            chip_x = chip.right + 9
        header = pygame.Rect(24, 112, surface.get_width() - 48, 42)
        panel(surface, header, alternate=True)
        columns = (42, 105, 365, 535, 650, 820, 1010)
        for value, x in zip(("Pos", "Racer", "Points", "Wins", "Pos. sum", "Best lap", "Races"), columns):
            text(surface, self.manager.fonts.body, value, (x, 123), color=ACCENT)
        y = 164
        podium_ids = {standing.racer_id for standing in standings[:3]}
        podium_colors = (ACCENT, (205, 220, 240), WARNING)
        for index, standing in enumerate(standings):
            row = pygame.Rect(24, y, surface.get_width() - 48, 30)
            pygame.draw.rect(surface, (35, 48, 68) if standing.racer_id in podium_ids else (19, 29, 45), row, border_radius=6)
            if standing.racer_id in podium_ids:
                rank_color = podium_colors[index]
                pygame.draw.rect(surface, rank_color, (row.x, row.y + 4, 3, row.height - 8), border_radius=2)
            else:
                rank_color = TEXT
            values = (
                index + 1,
                standing.racer_name,
                standing.points,
                standing.wins,
                standing.sum_finish_positions,
                "—" if standing.best_fastest_lap is None else f"{standing.best_fastest_lap:.2f}s",
                standing.races_entered,
            )
            for value, x in zip(values, columns):
                text(surface, self.manager.fonts.small if index < 3 else self.manager.fonts.body, value, (x, y + 7), color=rank_color if x == columns[0] else TEXT)
            y += 34
        history = championship.race_history
        if not standings:
            empty = pygame.Rect(220, 196, surface.get_width() - 440, 210)
            panel(surface, empty, alternate=True)
            text(surface, self.manager.fonts.heading, "Standings are ready for race results", (empty.centerx, empty.y + 56), color=TEXT, anchor="center")
            text(surface, self.manager.fonts.body, "Start a Quick Race or Championship to populate the table.", (empty.centerx, empty.y + 102), color=MUTED, anchor="center")
            text(surface, self.manager.fonts.body, "Merge, Quick, and Heap sort share the same standings order.", (empty.centerx, empty.y + 142), color=ACCENT_2, anchor="center")
        if history:
            race = history[self.race_index]
            history_panel = pygame.Rect(24, 512, surface.get_width() - 48, 116)
            panel(surface, history_panel, alternate=True)
            text(surface, self.manager.fonts.body, f"Race {self.race_index + 1}/{len(history)} results  [ / ]", (history_panel.x + 12, history_panel.y + 10), color=ACCENT_2)
            result_y = history_panel.y + 34
            for award in race.awards:
                performance = award.performance
                timing = (
                    f"finish {performance.finish_time:.2f}s"
                    if performance.finished and performance.finish_time is not None
                    else f"unfinished • L{performance.laps_completed} CP{performance.checkpoints_completed}"
                )
                fastest = "—" if performance.fastest_lap is None else f"{performance.fastest_lap:.2f}s"
                text(
                    surface,
                    self.manager.fonts.small,
                    _fit(self.manager.fonts.small, f"P{award.ordered_position}  {performance.racer_name}  {timing}  fastest {fastest}  +{award.points} pts", history_panel.width - 32),
                    (history_panel.x + 16, result_y),
                )
                result_y += 20
        draw_focus_help(surface, self.manager.fonts.small, "Tab/arrows select • Enter activate • sorting and top-k use production implementations")


class ScreenManager:
    """Own shared UI state while keeping simulation independent of rendering."""

    def __init__(self, surface: pygame.Surface) -> None:
        self.surface = surface
        self.fonts = Fonts()
        self.circuits = load_predefined_circuits()
        self.circuit_index = 0
        self.championship_mode = False
        self.race_laps = 2
        self.auto_route_human = True
        self.championship = Championship(expected_races=len(self.circuits))
        self.quick_championship = Championship(expected_races=1)
        self.race_engine: RaceEngine | None = None
        self._race_recorded = False
        self.running = True
        self.screens: dict[ScreenID, BaseScreen] = {
            ScreenID.MAIN_MENU: MainMenuScreen(self),
            ScreenID.TRACK_EXPLORER: TrackExplorerScreen(self),
            ScreenID.RACING: RacingScreen(self),
            ScreenID.ALGORITHM_LAB: AlgorithmLabScreen(self),
            ScreenID.CHAMPIONSHIP: ChampionshipDashboardScreen(self),
        }
        self.current_id = ScreenID.MAIN_MENU
        self.current.on_enter()

    @property
    def current(self) -> BaseScreen:
        return self.screens[self.current_id]

    @property
    def circuit(self):
        return self.circuits[self.circuit_index]

    @property
    def active_championship(self) -> Championship:
        return self.championship if self.championship_mode else self.quick_championship

    def switch(self, screen_id: ScreenID) -> None:
        self.current_id = screen_id
        self.current.on_enter()

    def select_circuit(self, delta: int) -> None:
        if self.championship_mode:
            return
        self.circuit_index = (self.circuit_index + delta) % len(self.circuits)

    def begin_quick_race(self) -> None:
        self.championship_mode = False
        self.quick_championship = Championship(expected_races=1)
        self.circuit_index = 0
        self.race_engine = None
        self.switch(ScreenID.TRACK_EXPLORER)

    def begin_championship(self) -> None:
        self.championship_mode = True
        self.championship = Championship(expected_races=len(self.circuits))
        self.circuit_index = 0
        self.race_engine = None
        self.switch(ScreenID.TRACK_EXPLORER)

    def start_selected_race(self) -> None:
        self.race_engine = RaceEngine(
            self.circuit,
            RaceConfig(
                laps=self.race_laps,
                fixed_dt=1.0 / 60.0,
                time_limit=180,
                auto_route_human=self.auto_route_human,
            ),
        )
        self._race_recorded = False
        racing = self.screens[ScreenID.RACING]
        assert isinstance(racing, RacingScreen)
        racing.buttons[-1].enabled = False
        self.switch(ScreenID.RACING)

    def record_current_race(self) -> None:
        if (
            self.race_engine is None
            or not self.race_engine.complete
            or self._race_recorded
        ):
            return
        self.active_championship.record_snapshot(self.race_engine.snapshot())
        self._race_recorded = True

    def start_next_championship_race(self) -> None:
        if not self.championship_mode or self.championship.complete:
            return
        self.circuit_index = self.championship.races_completed
        self.race_engine = None
        self.switch(ScreenID.TRACK_EXPLORER)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.QUIT:
            self.running = False
            return
        self.current.handle_event(event)

    def update(self, seconds: float) -> None:
        self.current.update(seconds)

    def draw(self) -> None:
        self.current.draw(self.surface)