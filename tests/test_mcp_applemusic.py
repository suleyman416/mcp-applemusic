import asyncio
import json
import sqlite3
import tempfile
import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path

import mcp_applemusic as mcp_am


class TestAppleMusicMCP(unittest.TestCase):

    def setUp(self):
        self.mock_as = patch('mcp_applemusic.run_applescript', return_value="OK").start()
        self.mock_url = patch('urllib.request.urlopen').start()
        mock_resp = MagicMock()
        mock_resp.read.return_value = json.dumps({"data": [], "props": {"pageProps": {"state": {"data": {"entity": {"title": "Test", "trackList": []}}}}}}).encode('utf-8')
        self.mock_url.return_value.__enter__.return_value = mock_resp

    def tearDown(self):
        patch.stopall()

    def test_all_74_tool_annotations_and_hints(self):
        tools = asyncio.run(mcp_am.mcp.list_tools())
        self.assertEqual(len(tools), 74)
        for t in tools:
            self.assertIsNotNone(t.annotations)
            self.assertIsInstance(t.annotations.readOnlyHint, bool)
            self.assertIsInstance(t.annotations.destructiveHint, bool)
            self.assertIsInstance(t.annotations.idempotentHint, bool)
            self.assertIsInstance(t.annotations.openWorldHint, bool)

    def test_playback_and_track_controls(self):
        self.assertIsNotNone(mcp_am.itunes_play())
        self.assertIsNotNone(mcp_am.itunes_pause())
        self.assertIsNotNone(mcp_am.itunes_next())
        self.assertIsNotNone(mcp_am.itunes_previous())
        self.assertIsNotNone(mcp_am.itunes_current_track())
        self.assertIsNotNone(mcp_am.itunes_set_volume(50))
        self.assertIsNotNone(mcp_am.itunes_mute(True))
        self.assertIsNotNone(mcp_am.itunes_set_shuffle_mode("songs"))
        self.assertIsNotNone(mcp_am.itunes_repeat("all"))
        self.assertIsNotNone(mcp_am.itunes_seek(15))
        self.assertIsNotNone(mcp_am.itunes_get_position())
        self.assertIsNotNone(mcp_am.itunes_favorite_track(True))
        self.assertIsNotNone(mcp_am.itunes_favorite_song("Song", True))
        self.assertIsNotNone(mcp_am.itunes_dislike_track(True))
        self.assertIsNotNone(mcp_am.itunes_rate_track(5))
        self.assertIsNotNone(mcp_am.itunes_favorite_album(True))
        self.assertIsNotNone(mcp_am.itunes_rate_album(5))
        self.assertIsNotNone(mcp_am.itunes_get_lyrics("Song"))
        self.assertIsNotNone(mcp_am.itunes_set_eq("Acoustic"))
        self.assertIsNotNone(mcp_am.itunes_open_location("https://music.apple.com"))
        self.assertIsNotNone(mcp_am.itunes_get_stream_info())

    def test_audio_inspection_and_tagging(self):
        self.assertIsNotNone(mcp_am.itunes_get_track_audio_info("Song"))
        self.assertIsNotNone(mcp_am.itunes_set_track_bpm(120, "Song"))
        self.assertIsNotNone(mcp_am.itunes_set_track_start_finish(0, 180, "Song"))
        self.assertIsNotNone(mcp_am.itunes_set_track_volume_adjustment(10, "Song"))
        self.assertIsNotNone(mcp_am.itunes_get_track_metadata("Song"))
        self.assertIsNotNone(mcp_am.itunes_edit_track_metadata(song="Song", genre="Rap"))
        self.assertIsNotNone(mcp_am.itunes_get_artwork_info("Song"))

    def test_library_and_catalog_discovery(self):
        self.assertIsNotNone(mcp_am.itunes_search("Dave"))
        self.assertIsNotNone(mcp_am.itunes_search_catalog("Dave"))
        self.assertIsNotNone(mcp_am.itunes_get_artist_top_tracks("Dave"))
        self.assertIsNotNone(mcp_am.itunes_get_artist_albums("Dave"))
        self.assertIsNotNone(mcp_am.itunes_play_song("Location"))

    def test_converters_and_ecosystem_curation(self):
        self.assertIsNotNone(mcp_am.itunes_import_from_spotify("https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M"))
        self.assertIsNotNone(mcp_am.itunes_generate_share_link("Song"))
        self.assertIsNotNone(mcp_am.itunes_get_top_charts("gb", 10))
        self.assertIsNotNone(mcp_am.itunes_get_new_releases("gb", 10))
        self.assertIsNotNone(mcp_am.itunes_dj_auto_transition("Party", 5))
        self.assertIsNotNone(mcp_am.itunes_get_listening_personality())

    def test_playlist_and_folder_management(self):
        self.assertIsNotNone(mcp_am.itunes_create_playlist("Test"))
        self.assertIsNotNone(mcp_am.itunes_create_playlist_folder("Folder"))
        self.assertIsNotNone(mcp_am.itunes_move_playlist_to_folder("Test", "Folder"))
        self.assertIsNotNone(mcp_am.itunes_set_playlist_description("Test", "Description"))
        self.assertIsNotNone(mcp_am.itunes_add_to_playlist("Song", "Test"))
        self.assertIsNotNone(mcp_am.itunes_remove_from_playlist("Song", "Test"))
        self.assertIsNotNone(mcp_am.itunes_move_playlist_track("Test", 1, 2))
        self.assertIsNotNone(mcp_am.itunes_sort_playlist("Test", "title"))
        self.assertIsNotNone(mcp_am.itunes_favorite_playlist("Test", True))
        self.assertIsNotNone(mcp_am.itunes_duplicate_playlist("Test", "Copy"))
        self.assertIsNotNone(mcp_am.itunes_merge_playlists("Test", "Copy", "Merged"))
        self.assertIsNotNone(mcp_am.itunes_find_duplicates("Test", False))
        self.assertIsNotNone(mcp_am.itunes_delete_playlist("Test"))
        self.assertIsNotNone(mcp_am.itunes_list_playlists())
        self.assertIsNotNone(mcp_am.itunes_get_playlist_tracks("Test"))
        self.assertIsNotNone(mcp_am.itunes_get_playlist_summary("Test"))
        self.assertIsNotNone(mcp_am.itunes_export_playlist("Test", "json"))
        self.assertIsNotNone(mcp_am.itunes_export_playlist("Test", "csv"))
        self.assertIsNotNone(mcp_am.itunes_export_playlist("Test", "markdown"))
        self.assertIsNotNone(mcp_am.itunes_export_playlist("Test", "m3u8"))
        self.assertIsNotNone(mcp_am.itunes_generate_energy_mix("Test", "warmup_to_peak"))
        with tempfile.NamedTemporaryFile("w", suffix=".m3u8", delete=False) as tf:
            tf.write("#EXTM3U\n#EXTINF:180,Dave - Location\nLocation.mp3\n")
            temp_m3u = tf.name
        try:
            self.assertIsNotNone(mcp_am.itunes_import_m3u(temp_m3u, "ImportTest"))
        finally:
            Path(temp_m3u).unlink(missing_ok=True)

    def test_journal_and_replay_analytics(self):
        self.assertIsNotNone(mcp_am.itunes_sync_library_history())
        self.assertIsNotNone(mcp_am.itunes_get_monthly_replay(2026, 8))
        self.assertIsNotNone(mcp_am.itunes_get_listening_history(10))
        self.assertIsNotNone(mcp_am.itunes_get_listening_stats_by_date("2026-08-01", "2026-08-31"))
        self.assertIsNotNone(mcp_am.itunes_log_current_play())

    def test_devices_and_ui_controls(self):
        self.assertIsNotNone(mcp_am.itunes_list_devices())
        self.assertIsNotNone(mcp_am.itunes_set_device("AirPods"))
        self.assertIsNotNone(mcp_am.itunes_set_device_volume("AirPods", 80))
        self.assertIsNotNone(mcp_am.itunes_set_multi_room_audio("AirPods", "AirPods:80", 75))
        self.assertIsNotNone(mcp_am.itunes_get_selected_tracks())
        self.assertIsNotNone(mcp_am.itunes_set_miniplayer(True))
        self.assertIsNotNone(mcp_am.itunes_reveal_track("Song"))
        self.assertIsNotNone(mcp_am.itunes_get_stats())
        self.assertIsNotNone(mcp_am.itunes_start_auto_dj("dave", "adaptive", 140))
        self.assertIsNotNone(mcp_am.itunes_get_dj_status())
        self.assertIsNotNone(mcp_am.itunes_stop_auto_dj())

    def test_artist_splitting_helper(self):
        self.assertEqual(mcp_am._split_artists("Dave & Kano"), ["Dave", "Kano"])
        self.assertEqual(mcp_am._split_artists("Victony, Rema & Tempoe"), ["Victony", "Rema", "Tempoe"])
        self.assertIn("Dave", mcp_am._split_artists("Headie One", "18HUNNA (feat. Dave)"))
        self.assertEqual(mcp_am._split_artists("Stormzy", "Lessons"), ["Stormzy"])

    def test_database_persistence_layer(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_db = Path(tmpdir) / "test_history.db"
            orig_db = mcp_am.DB_PATH
            try:
                mcp_am.DB_PATH = temp_db
                mcp_am._init_db()
                self.assertTrue(temp_db.exists())
                conn = sqlite3.connect(temp_db)
                cursor = conn.cursor()
                cursor.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='plays'")
                self.assertEqual(cursor.fetchone()[0], 1)
                conn.close()
            finally:
                mcp_am.DB_PATH = orig_db


    def test_rate_limiter_safety_guard(self):
        limiter = mcp_am.RateLimiter(max_calls=3, period_seconds=0.1)
        for _ in range(3):
            limiter.acquire()
        self.assertEqual(len(limiter.timestamps), 3)

    def test_applescript_injection_prevented_across_tools(self):
        payload = 'evil\\" & (do shell script "id") --\nend tell'
        self.mock_as.reset_mock()

        with patch("sys.platform", "darwin"):
            mcp_am.itunes_search(payload)
            mcp_am.itunes_play_song(payload)
            mcp_am.itunes_create_playlist(payload)
            mcp_am.itunes_add_to_playlist(payload, payload)
            mcp_am.itunes_get_playlist_tracks(payload)
            mcp_am.itunes_set_device(payload)
            mcp_am.itunes_export_playlist(payload)
            mcp_am.itunes_get_playlist_summary(payload)
            mcp_am.itunes_move_playlist_track(payload, 1, 2)
            mcp_am.itunes_remove_from_playlist(payload, payload)
            mcp_am.itunes_favorite_song(payload)
            mcp_am.itunes_set_eq(payload)
            mcp_am.itunes_favorite_playlist(payload)
            mcp_am.itunes_delete_playlist(payload)
            mcp_am.itunes_duplicate_playlist(payload, payload)
            mcp_am.itunes_merge_playlists(payload, payload, payload)
            mcp_am.itunes_find_duplicates(payload)
            mcp_am.itunes_get_track_audio_info(payload)
            mcp_am.itunes_set_track_bpm(120, payload)
            mcp_am.itunes_set_track_start_finish(0, 10, payload)
            mcp_am.itunes_set_track_volume_adjustment(0, payload)
            mcp_am.itunes_get_track_metadata(payload)
            mcp_am.itunes_edit_track_metadata(song=payload, genre=payload, composer=payload, comment=payload)
            mcp_am.itunes_get_artwork_info(payload)
            mcp_am.itunes_set_device_volume(payload, 50)
            mcp_am.itunes_open_location(payload)
            mcp_am.itunes_create_playlist_folder(payload)
            mcp_am.itunes_move_playlist_to_folder(payload, payload)
            mcp_am.itunes_set_playlist_description(payload, payload)
            mcp_am.itunes_reveal_track(payload)
            mcp_am.itunes_dj_auto_transition(payload)
            mcp_am.itunes_generate_energy_mix(payload)

        self.assertGreaterEqual(self.mock_as.call_count, 32)
        for call in self.mock_as.call_args_list:
            script = call.args[0]
            args = call.args[1] if len(call.args) > 1 else []
            self.assertNotIn("evil", script)
            self.assertNotIn("do shell script", script)
            self.assertTrue(any(payload in str(a) for a in args))

    def test_spotify_and_m3u_import_pass_untrusted_titles_via_argv(self):
        evil_playlist = 'x" & (run script "do shell script \\"id\\"") & "'
        evil_track = 'track\\" & (run script "id") --'

        spotify_html = (
            '<script id="__NEXT_DATA__" type="application/json">'
            + json.dumps({
                "props": {
                    "pageProps": {
                        "state": {
                            "data": {
                                "entity": {
                                    "title": evil_playlist,
                                    "trackList": [{"title": evil_track, "subtitle": "Artist"}],
                                }
                            }
                        }
                    }
                }
            })
            + "</script>"
        ).encode("utf-8")

        mock_resp = MagicMock()
        mock_resp.read.return_value = spotify_html
        self.mock_url.return_value.__enter__.return_value = mock_resp

        self.mock_as.reset_mock()
        mcp_am.itunes_import_from_spotify("https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M")
        self.assertEqual(self.mock_as.call_count, 2)
        for call in self.mock_as.call_args_list:
            script, args = call.args[0], call.args[1]
            self.assertNotIn("do shell script", script)
            self.assertNotIn("run script", script)
            self.assertIn(evil_playlist, args)

        self.mock_as.reset_mock()
        with patch("sys.platform", "darwin"), tempfile.TemporaryDirectory() as tmpdir:
            m3u_path = Path(tmpdir) / 'evil\\".m3u8'
            m3u_path.write_text(f"#EXTM3U\n#EXTINF:180,Artist - {evil_track}\nmissing.mp3\n", encoding="utf-8")
            mcp_am.itunes_import_m3u(str(m3u_path))

        self.assertEqual(self.mock_as.call_count, 2)
        for call in self.mock_as.call_args_list:
            script, args = call.args[0], call.args[1]
            self.assertNotIn("run script", script)
            self.assertIn('evil\\"', args)

    def test_captured_scripts_compile_with_osacompile(self):
        import sys
        import subprocess
        if sys.platform != "darwin":
            self.skipTest("macOS only")

        self.mock_as.reset_mock()
        mcp_am.itunes_search("q")
        mcp_am.itunes_play_song("q")
        mcp_am.itunes_create_playlist("p")
        mcp_am.itunes_add_to_playlist("s", "p")
        mcp_am.itunes_get_playlist_tracks("p")
        mcp_am.itunes_set_device("d")
        mcp_am.itunes_export_playlist("p")
        mcp_am.itunes_get_playlist_summary("p")
        mcp_am.itunes_move_playlist_track("p", 1, 2)
        mcp_am.itunes_remove_from_playlist("s", "p")
        mcp_am.itunes_set_eq("Flat")
        mcp_am.itunes_delete_playlist("p")
        mcp_am.itunes_duplicate_playlist("p1", "p2")
        mcp_am.itunes_merge_playlists("p1", "p2", "p3")
        mcp_am.itunes_find_duplicates("p")
        mcp_am.itunes_get_track_audio_info("s")
        mcp_am.itunes_set_track_bpm(120, "s")
        mcp_am.itunes_set_track_start_finish(1, 10, "s")
        mcp_am.itunes_get_track_metadata("s")
        mcp_am.itunes_edit_track_metadata(song="s", genre="Pop", composer="C", comment="N", year=2025, track_number=1)
        mcp_am.itunes_get_artwork_info("s")
        mcp_am.itunes_set_device_volume("d", 50)
        mcp_am.itunes_open_location("https://music.apple.com")
        mcp_am.itunes_create_playlist_folder("f")
        mcp_am.itunes_move_playlist_to_folder("p", "f")
        mcp_am.itunes_set_playlist_description("p", "desc")
        mcp_am.itunes_reveal_track("s")
        mcp_am.itunes_dj_auto_transition("p")

        unique_scripts = {call.args[0] for call in self.mock_as.call_args_list}
        for s in unique_scripts:
            proc = subprocess.run(["osacompile", "-o", "/dev/null", "-e", s], capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, msg=f"osacompile failed: {proc.stderr}\nScript:\n{s}")


class TestRunAppleScriptSecurity(unittest.TestCase):

    def test_run_applescript_passes_argv_with_separator(self):
        with patch("sys.platform", "darwin"), patch("subprocess.run") as mock_sub:
            mock_sub.return_value = MagicMock(returncode=0, stdout="ok\n", stderr="")
            res = mcp_am.run_applescript(
                "on run argv\nreturn item 1 of argv\nend run",
                ["--flag", 'x" & (do shell script "id") --\n\x00']
            )
            self.assertEqual(res, "ok")
            cmd = mock_sub.call_args.args[0]
            self.assertEqual(
                cmd,
                [
                    "osascript",
                    "-e",
                    "on run argv\nreturn item 1 of argv\nend run",
                    "--",
                    "--flag",
                    'x" & (do shell script "id") --\n',
                ],
            )

    def test_real_osascript_argv_handling(self):
        import sys
        if sys.platform != "darwin":
            self.skipTest("macOS only")

        echo_script = "on run argv\nreturn item 1 of argv\nend run"
        for val in ['x" & (do shell script "id") --', '\\"end tell', '-flag', 'line1\nline2']:
            self.assertEqual(mcp_am.run_applescript(echo_script, [val]), val)

    def test_readonly_tools_have_no_subprocess_or_db_writes(self):
        import ast
        src = Path(mcp_am.__file__).read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                for dec in node.decorator_list:
                    dec_src = ast.get_source_segment(src, dec) or ""
                    if "readOnlyHint=True" in dec_src:
                        fn_src = ast.get_source_segment(src, node) or ""
                        self.assertNotIn("run_applescript", fn_src, msg=f"{node.name} calls run_applescript with readOnlyHint=True")
                        self.assertNotIn("subprocess", fn_src, msg=f"{node.name} uses subprocess with readOnlyHint=True")
                        self.assertNotIn("_init_db", fn_src, msg=f"{node.name} calls _init_db with readOnlyHint=True")

    def test_readonly_analytics_do_not_create_db(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_db = Path(tmpdir) / "nonexistent_history.db"
            orig_db = mcp_am.DB_PATH
            try:
                mcp_am.DB_PATH = missing_db
                self.assertIn("No listening journal data", mcp_am.itunes_get_monthly_replay(2026, 8))
                self.assertIn("No listening history", mcp_am.itunes_get_listening_history(10))
                self.assertIn("No listening data", mcp_am.itunes_get_listening_stats_by_date("2026-08-01", "2026-08-31"))
                self.assertIn("Not enough listening journal data", mcp_am.itunes_get_listening_personality())
                self.assertFalse(missing_db.exists())
            finally:
                mcp_am.DB_PATH = orig_db


if __name__ == "__main__":
    unittest.main()
