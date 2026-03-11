/** @odoo-module **/

import { Component, onMounted, onWillUnmount } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

class QuotationRefreshComponent extends Component {
    setup() {
        this.bus = useService("bus");

        const onNotification = (event) => {
            for (const [channel, payload] of event.detail) {
                if (
                    channel === "quotation_refresh" &&
                    payload?.event === "refresh_quotation_page" &&
                    payload?.message?.refresh
                ) {
                    console.log("🔄 Bus Message Received: Reloading...");
                    window.location.reload();
                }
            }
        };

        onMounted(() => {
            console.log("✅ QuotationRefreshComponent Mounted");
            this.bus.addEventListener("notification", onNotification);
        });

        onWillUnmount(() => {
            this.bus.removeEventListener("notification", onNotification);
        });
    }
}

QuotationRefreshComponent.template =
    "send_whatsapp_message_odoo04.QuotationRefreshComponent";

registry
    .category("main_components")
    .add("QuotationRefreshComponent", QuotationRefreshComponent);
