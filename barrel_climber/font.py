"""Tiny built-in 3x5 bitmap font (no font files needed)."""

from __future__ import annotations

import pygame

GLYPH_W = 3
GLYPH_H = 5
SPACING = 1

_GLYPHS: dict[str, tuple[str, ...]] = {
    "A": (".#.", "#.#", "###", "#.#", "#.#"), "B": ("##.", "#.#", "##.", "#.#", "##."),
    "C": (".##", "#..", "#..", "#..", ".##"), "D": ("##.", "#.#", "#.#", "#.#", "##."),
    "E": ("###", "#..", "##.", "#..", "###"), "F": ("###", "#..", "##.", "#..", "#.."),
    "G": (".##", "#..", "#.#", "#.#", ".##"), "H": ("#.#", "#.#", "###", "#.#", "#.#"),
    "I": ("###", ".#.", ".#.", ".#.", "###"), "J": ("..#", "..#", "..#", "#.#", ".#."),
    "K": ("#.#", "#.#", "##.", "#.#", "#.#"), "L": ("#..", "#..", "#..", "#..", "###"),
    "M": ("#.#", "###", "###", "#.#", "#.#"), "N": ("##.", "#.#", "#.#", "#.#", "#.#"),
    "O": (".#.", "#.#", "#.#", "#.#", ".#."), "P": ("##.", "#.#", "##.", "#..", "#.."),
    "Q": (".#.", "#.#", "#.#", "##.", ".##"), "R": ("##.", "#.#", "##.", "#.#", "#.#"),
    "S": (".##", "#..", ".#.", "..#", "##."), "T": ("###", ".#.", ".#.", ".#.", ".#."),
    "U": ("#.#", "#.#", "#.#", "#.#", "###"), "V": ("#.#", "#.#", "#.#", "#.#", ".#."),
    "W": ("#.#", "#.#", "###", "###", "#.#"), "X": ("#.#", "#.#", ".#.", "#.#", "#.#"),
    "Y": ("#.#", "#.#", ".#.", ".#.", ".#."), "Z": ("###", "..#", ".#.", "#..", "###"),
    "0": ("###", "#.#", "#.#", "#.#", "###"), "1": (".#.", "##.", ".#.", ".#.", "###"),
    "2": ("##.", "..#", ".#.", "#..", "###"), "3": ("##.", "..#", ".#.", "..#", "##."),
    "4": ("#.#", "#.#", "###", "..#", "..#"), "5": ("###", "#..", "##.", "..#", "##."),
    "6": (".##", "#..", "###", "#.#", "###"), "7": ("###", "..#", ".#.", ".#.", ".#."),
    "8": ("###", "#.#", "###", "#.#", "###"), "9": ("###", "#.#", "###", "..#", "##."),
    " ": ("...", "...", "...", "...", "..."), ":": ("...", ".#.", "...", ".#.", "..."),
    "-": ("...", "...", "###", "...", "..."), "!": (".#.", ".#.", ".#.", "...", ".#."),
    ".": ("...", "...", "...", "...", ".#."), ",": ("...", "...", "...", ".#.", "#.."),
    "/": ("..#", "..#", ".#.", "#..", "#.."), ">": ("#..", ".#.", "..#", ".#.", "#.."),
    "_": ("...", "...", "...", "...", "###"), "?": ("##.", "..#", ".#.", "...", ".#."),
    "=": ("...", "###", "...", "###", "..."), "(": (".#.", "#..", "#..", "#..", ".#."),
    ")": (".#.", "..#", "..#", "..#", ".#."), "<": ("..#", ".#.", "#..", ".#.", "..#"),
}

SUPPORTED_CHARS = frozenset(_GLYPHS)


def text_width(text: str) -> int:
    if not text:
        return 0
    return len(text) * (GLYPH_W + SPACING) - SPACING


def draw_text(surface: pygame.Surface, text: str, x: int, y: int,
              color: tuple[int, int, int]) -> None:
    """Draw upper-case text; unknown characters render as blanks."""
    for i, ch in enumerate(text.upper()):
        glyph = _GLYPHS.get(ch, _GLYPHS[" "])
        gx = x + i * (GLYPH_W + SPACING)
        for row, line in enumerate(glyph):
            for col, cell in enumerate(line):
                if cell == "#":
                    surface.fill(color, (gx + col, y + row, 1, 1))


def draw_text_big_centered(surface: pygame.Surface, text: str, y: int,
                           color: tuple[int, int, int], scale: int) -> None:
    """Centered text enlarged by an integer factor (for titles)."""
    w = text_width(text)
    if w == 0:
        return
    small = pygame.Surface((w, GLYPH_H), pygame.SRCALPHA)
    draw_text(small, text, 0, 0, color)
    big = pygame.transform.scale(small, (w * scale, GLYPH_H * scale))
    surface.blit(big, ((surface.get_width() - w * scale) // 2, y))


def draw_text_centered(surface: pygame.Surface, text: str, y: int,
                       color: tuple[int, int, int]) -> None:
    draw_text(surface, text, (surface.get_width() - text_width(text)) // 2, y, color)
