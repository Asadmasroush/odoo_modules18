/** @odoo-module **/ 

import { registry } from "@web/core/registry";
import { hierarchyView } from "@web_hierarchy/hierarchy_view";
import { HrCoeHierarchyRenderer } from "./hr_coe_hierarchy_renderer";

export const hrCoeHierarchyView = {
    ...hierarchyView,
    Renderer: HrCoeHierarchyRenderer,
};

registry.category("views").add("hr_coe_hierarchy", hrCoeHierarchyView);
