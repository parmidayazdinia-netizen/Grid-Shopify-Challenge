# Dungeon crawler requirements

The player explores an open 6 × 6 dungeon, collects one key, and wins by reaching the exit with the key in their inventory.

## Setup

- Use 1-based coordinates in `(row, column)` order. Rows increase downward and columns increase to the right.
- On each call to `init()`, start a new game. Place the player at `(1, 1)` with an empty inventory and the exit at `(6, 6)`.
- Place one key at random in any of the 34 cells other than the start and exit. The example position `(5, 2)` is one possible placement.
- All cells are traversable. No walls, pathfinding, or shortest-path check are needed.

## Movement and interactions

1. Each call to `move(direction)` attempts one step up, down, left, or right. Diagonal moves are unavailable.
2. If the destination is outside the grid, leave the game state unchanged.
3. After a valid step, update the player's position. If the player lands on the key, remove it from the grid and add it to the inventory in the same move. Revisiting that cell does not award another key.
4. The player can stand on the exit without the key. In that case, expose a state indicating that the exit requires the key. Keep the game active so the player can leave and continue searching.
5. Landing on the exit with the key ends the game in success. Collecting the key elsewhere does not end the game.

## Design review

Keep `Game` responsible for coordinating each move. The following division keeps the rules in one place and the supporting types small.

| Component | Recommended responsibility |
| --- | --- |
| `Game` | Own the grid, player, key and exit positions, and game status. Provide `init()` and `move(direction)`. Resolve bounds, movement, pickup, and exit checks in that order. |
| `Player` | Hold the current position and inventory. A collection of item identifiers is sufficient. |
| `Grid` | Hold the dimensions and provide `inBounds(row, col)`. A bounds check is sufficient to represent this open board. |
| Key and exit | Use a shared position type for both. An absent key position means the key has been collected. The exit position stays fixed. |

**Movement clarification.** The “only up and down” assumption conflicts with the four directions in the minimum requirements. Vertical movement alone would keep the player in column 1 and make the exit unreachable. This specification therefore allows all four cardinal directions.

**Exit state.** Treat the exit as open when the player holds the key. Its locked feedback can be derived from the player's position and inventory, so it clears naturally when the player steps away. Store success as a terminal game status and ignore further moves until `init()` starts another game.

**Testing random placement.** Let tests supply a deterministic random source so they can exercise known layouts without changing the placement rules.

## Acceptance checks

| Scenario | Expected result |
| --- | --- |
| Start or restart a game | The game is active, the player and exit occupy their specified corners, the inventory is empty, and exactly one key occupies an eligible cell. |
| Move right then down from the start | The player visits `(1, 2)` then `(2, 2)`. Moving left then up returns the player to the start. |
| Attempt to cross any board edge | The position, inventory, key placement, and game status stay unchanged. |
| Enter the exit before collecting the key | The player stands at `(6, 6)`, sees that the key is required, and can move away. |
| Step onto the key, leave, and revisit its cell | The key disappears on the first visit. The inventory contains one key throughout the remaining steps and play continues. |
| Reach the exit after collecting the key | The game reports success. Subsequent movement leaves the completed game unchanged. |
