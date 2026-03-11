/** @odoo-module **/

import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { patch } from "@web/core/utils/patch";


patch(PaymentScreen.prototype, {
    async _finalizeValidation() {
        const result = await super._finalizeValidation(...arguments);

        const order = this.currentOrder;

        if (order.is_to_invoice() && order.raw?.id) {
            const invoiceName = await this.pos.data.call(
                "pos.order",
                "get_invoice_name",
                [order.raw.id]
            );

            order.invoice_name = invoiceName;
        }
        return result;
    },
});