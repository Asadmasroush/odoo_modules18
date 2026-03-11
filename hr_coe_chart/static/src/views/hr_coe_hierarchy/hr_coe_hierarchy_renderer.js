/** @odoo-module **/ 

import { Avatar } from "@mail/views/web/fields/avatar/avatar";

import { HierarchyRenderer } from "@web_hierarchy/hierarchy_renderer";
import { HrCoeHierarchyCard } from "./hr_coe_hierarchy_card";

export class HrCoeHierarchyRenderer extends HierarchyRenderer {
    static template = "hr_coe_chart.HrCoeHierarchyRenderer";
    static components = {
        ...HierarchyRenderer.components,
        HierarchyCard: HrCoeHierarchyCard,
        Avatar,
    };
}
