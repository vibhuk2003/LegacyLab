import pytest

from envs.legacy_data.env import LegacyLabEnvironment
from envs.legacy_data.models import LegacyAction


@pytest.fixture
def env():
    instance = LegacyLabEnvironment()
    yield instance
    instance.conn.close()


def test_reset_recreates_seed_data_and_episode(env):
    old_episode = env.state.episode_id
    env.step(LegacyAction(action_type="execute_sql", sql_query="DELETE FROM usr_accnts"))
    observation = env.reset(episode_id="test-episode")
    rows = env.step(LegacyAction(action_type="execute_sql", sql_query="SELECT COUNT(*) AS n FROM usr_accnts"))
    assert observation.success
    assert env.state.episode_id == "test-episode"
    assert env.state.episode_id != old_episode
    assert rows.data == [{"n": 4}]


def test_select_returns_named_columns_and_rows(env):
    result = env.step(LegacyAction(action_type="execute_sql", sql_query="SELECT username, balance_str FROM usr_accnts ORDER BY id"))
    assert result.success
    assert result.data[0] == {"username": "alice_99", "balance_str": "$1500.50"}
    assert result.reward == pytest.approx(0.01)


def test_sql_errors_are_reported_without_crashing(env):
    result = env.step(LegacyAction(action_type="execute_sql", sql_query="SELECT * FROM missing_table"))
    assert not result.success
    assert "no such table" in result.error_message


def test_easy_grader(env):
    assert env.step(LegacyAction(action_type="submit_solution", answer="3450.75")).reward == 1.0


def test_medium_grader_requires_deduped_max_stock_rows(env):
    env.reset(task_level="medium")
    env.step(LegacyAction(action_type="execute_sql", sql_query="DELETE FROM inventory WHERE id IN (2, 4)"))
    env.step(LegacyAction(action_type="execute_sql", sql_query="UPDATE inventory SET stock_count=42 WHERE id=1"))
    result = env.step(LegacyAction(action_type="submit_solution"))
    assert result.reward == 1.0


def test_hard_grader_checks_schema_and_preserved_rows(env):
    env.reset(task_level="hard")
    env.step(LegacyAction(action_type="execute_sql", sql_query="ALTER TABLE transactions RENAME COLUMN transaction_id TO old_id"))
    env.step(LegacyAction(action_type="execute_sql", sql_query="ALTER TABLE transactions ADD COLUMN transaction_id TEXT"))
    result = env.step(LegacyAction(action_type="submit_solution"))
    assert result.reward == 1.0


def test_invalid_action_is_a_structured_failure(env):
    result = env.step({"action_type": "unknown"})
    assert not result.success
    assert "Invalid action" in result.error_message
