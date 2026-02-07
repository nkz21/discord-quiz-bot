import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from services.game_manager import GameManager

@pytest.mark.asyncio
async def test_create_game():
    """Test création d'une partie"""
    db = AsyncMock()
    db.get_active_game.return_value = None
    db.create_game.return_value = 1
    db.get_active_game.return_value = {
        'id': 1,
        'guild_id': 123,
        'channel_id': 456,
        'game_master_id': 789,
        'state': 'lobby',
        'current_round': 0
    }
    
    manager = GameManager(db)
    game = await manager.create_game(123, 456, 789)
    
    assert game is not None
    assert game.id == 1
    assert game.state.value == 'lobby'

@pytest.mark.asyncio
async def test_cannot_create_duplicate_game():
    """Test impossibilité de créer 2 parties simultanées"""
    db = AsyncMock()
    db.get_active_game.return_value = {'id': 1}
    
    manager = GameManager(db)
    game = await manager.create_game(123, 456, 789)
    
    assert game is None
