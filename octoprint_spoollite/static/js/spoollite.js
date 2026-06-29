$(function () {
    function SpoolLiteViewModel(parameters) {
        var self = this;

        self.spools = ko.observableArray([]);
        self.selectedSpool = ko.observable(null);
        self.selectedSpoolId = ko.observable();

        self.remaining = ko.pureComputed(function () {
            var spool = self.selectedSpool();
            if (!spool) return "";
            return Math.max(0, spool.weight - spool.used).toFixed(2);
        });

        self.loadSpools = function () {
            OctoPrint.simpleApiCommand("spoollite", "list_spools", {})
                .done(function (response) {
                    self.spools(response.spools || []);
                    if (response.selected) {
                        self.selectedSpool(response.selected);
                        self.selectedSpoolId(response.selected.id);
                    }
                });
        };

        self.saveSelection = function () {
            OctoPrint.simpleApiCommand("spoollite", "select_spool", {
                spool_id: self.selectedSpoolId()
            }).done(function (response) {
                self.selectedSpool(response.selected);
                new PNotify({
                    title: "SpoolLite",
                    text: "Selected spool saved.",
                    type: "success"
                });
            });
        };

        self.onBeforeBinding = function () {
            self.loadSpools();
        };
    }

    OCTOPRINT_VIEWMODELS.push({
        construct: SpoolLiteViewModel,
        dependencies: [],
        elements: [
    "#settings_plugin_spoollite",
    "#sidebar_plugin_spoollite"
]
    });
});
