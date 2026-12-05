import json
import sys
import unittest
from pathlib import Path
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import restore_bots  # noqa: E402


class RestoreBotsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace_root = restore_bots.find_workspace_root()
        self.roster_path = self.workspace_root / ".agents" / "bot_roster.json"
        self.roster = restore_bots.load_roster(self.roster_path)

    def test_roster_is_valid_and_has_expected_bots(self) -> None:
        errors = restore_bots.validate_roster(self.roster, self.workspace_root)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(self.roster["bots"]), 11)

    def test_placeholder_substitution_removes_token(self) -> None:
        fake_root = Path("/tmp/new_device/AI_video_tiktok")
        for bot in self.roster["bots"]:
            rendered = restore_bots.render_startup_prompt(bot["startup_prompt"], fake_root)
            self.assertNotIn("{WORKSPACE_ROOT}", rendered)
            self.assertIn(fake_root.as_posix(), rendered)

    def test_deduplication_matches_by_title_or_roster_tag(self) -> None:
        bot = self.roster["bots"][0]
        by_title = [
            {
                "id": "conv-1",
                "annotations": {"title": f"  {bot['title'].upper()}  "},
                "metadata": {"tags": []},
            }
        ]
        self.assertEqual(
            restore_bots.find_matching_conversation(bot, by_title)["id"], "conv-1"
        )

        by_tag = [
            {
                "id": "conv-2",
                "annotations": {"title": "Renamed By User"},
                "metadata": {"tags": [restore_bots.roster_tag_for(bot["bot_id"])]},
            }
        ]
        self.assertEqual(
            restore_bots.find_matching_conversation(bot, by_tag)["id"], "conv-2"
        )

    def test_select_bots_filtering(self) -> None:
        picked = restore_bots.select_bots(self.roster["bots"], "bot_stickman_video_studio")
        self.assertEqual(len(picked), 1)
        self.assertEqual(picked[0]["bot_id"], "bot_stickman_video_studio")
        with self.assertRaises(ValueError):
            restore_bots.select_bots(self.roster["bots"], "nonexistent_bot_xyz")

    def test_build_tags_appends_unique_roster_tag(self) -> None:
        bot = {"bot_id": "bot_demo", "tags": ["tag-a", "roster:bot_demo", "tag-b"]}
        self.assertEqual(restore_bots.build_tags(bot), ["tag-a", "roster:bot_demo", "tag-b"])

    def test_apply_mode_creates_only_missing_bots(self) -> None:
        existing = [
            {
                "id": "existing-stickman",
                "annotations": {"title": "Bot_stickman_video_studio"},
                "metadata": {"tags": ["bot-stickman"]},
            }
        ]
        fake_client = mock.Mock()
        fake_client.list_conversations.return_value = existing
        fake_client.create_conversation.side_effect = lambda **kw: {"id": f"new-{kw['title'][:10]}"}

        with mock.patch.object(
            restore_bots.ConversationServiceClient, "from_env", return_value=fake_client
        ):
            rc = restore_bots.main(["--apply", "--no-prompt", "--project-id", "proj-test", "--json"])
            self.assertEqual(rc, 0)
            # 1 already existed => remaining bots created
            self.assertEqual(
                fake_client.create_conversation.call_count,
                len(self.roster["bots"]) - 1,
            )
            for call in fake_client.create_conversation.call_args_list:
                self.assertEqual(call.kwargs["project_id"], "proj-test")
                self.assertIsNone(call.kwargs["prompt_text"])


if __name__ == "__main__":
    unittest.main()
