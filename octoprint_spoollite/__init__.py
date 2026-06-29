import os
import sqlite3

import octoprint.plugin
from flask import jsonify


class SpoolLitePlugin(
    octoprint.plugin.StartupPlugin,
    octoprint.plugin.SimpleApiPlugin,
    octoprint.plugin.TemplatePlugin,
    octoprint.plugin.AssetPlugin,
):

    def on_after_startup(self):
        self._logger.info("SpoolLite started")

    def get_db_path(self):
        return os.path.expanduser(
            "~/.octoprint/data/filamentmanager/filament.db"
        )

    def query(self, sql, args=()):
        conn = sqlite3.connect(self.get_db_path())
        conn.row_factory = sqlite3.Row
        try:
            cur = conn.execute(sql, args)
            return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    def execute(self, sql, args=()):
        conn = sqlite3.connect(self.get_db_path())
        try:
            conn.execute(sql, args)
            conn.commit()
        finally:
            conn.close()

    def list_spools(self):
        return self.query("""
            SELECT
                spools.id,
                spools.name,
                spools.cost,
                spools.weight,
                spools.used,
                spools.temp_offset,
                profiles.vendor,
                profiles.material,
                profiles.density,
                profiles.diameter
            FROM spools
            JOIN profiles
                ON profiles.id = spools.profile_id
            ORDER BY spools.name
        """)

    def get_selected_spool(self):
        rows = self.query("""
            SELECT
                selections.tool,
                selections.client_id,
                spools.id,
                spools.name,
                spools.cost,
                spools.weight,
                spools.used,
                spools.temp_offset,
                profiles.vendor,
                profiles.material,
                profiles.density,
                profiles.diameter
            FROM selections
            LEFT JOIN spools
                ON spools.id = selections.spool_id
            LEFT JOIN profiles
                ON profiles.id = spools.profile_id
            WHERE selections.tool = 0
              AND selections.client_id = 'default'
        """)

        return rows[0] if rows else None

    def select_spool(self, spool_id):
        self.execute("""
            REPLACE INTO selections
                (tool, client_id, spool_id)
            VALUES
                (0, 'default', ?)
        """, (spool_id,))

    ## ---------- API ----------

    def get_api_commands(self):
        return {
            "list_spools": [],
            "get_selected_spool": [],
            "select_spool": ["spool_id"]
        }

    def on_api_command(self, command, data):

        if command == "list_spools":
            return jsonify({
                "spools": self.list_spools(),
                "selected": self.get_selected_spool()
            })

        elif command == "get_selected_spool":
            return jsonify({
                "selected": self.get_selected_spool()
            })

        elif command == "select_spool":
            self.select_spool(int(data["spool_id"]))
            return jsonify({
                "ok": True,
                "selected": self.get_selected_spool()
            })

    ## ---------- UI ----------

    def get_template_configs(self):
        return [
            dict(
                type="settings",
                name="SpoolLite",
                custom_bindings=True
            )
        ]

    def get_assets(self):
        return dict(
            js=["js/spoollite.js"],
            css=["css/spoollite.css"]
        )


__plugin_name__ = "SpoolLite"
__plugin_pythoncompat__ = ">=3.8,<4"


def __plugin_load__():
    global __plugin_implementation__
    __plugin_implementation__ = SpoolLitePlugin()
