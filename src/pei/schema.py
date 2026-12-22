"""The ordered schema contract is shared by ingestion, export and database build."""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Table:
    pk: str
    columns: dict[str, str]
    nullable: tuple[str, ...] = ()
    enums: dict[str, tuple[str, ...]] = field(default_factory=dict)
    refs: dict[str, str] = field(default_factory=dict)

CATEGORIES = ("Label alignment", "Seal defect", "Print quality", "Carton damage", "Inspection failure")
SCHEMA = {
    "lines": Table("line_id", {"line_id":"text","line_name":"text","area":"text"}),
    "equipment": Table("equipment_id", {"equipment_id":"text","line_id":"text","equipment_name":"text"}, refs={"line_id":"lines"}),
    "products": Table("product_id", {"product_id":"text","product_name":"text","format":"text"}),
    "owners": Table("owner_id", {"owner_id":"text","owner_name":"text","team":"text"}),
    "defect_categories": Table("category_id", {"category_id":"text","category_name":"text"}),
    "batches": Table("batch_id", {"batch_id":"text","line_id":"text","equipment_id":"text","product_id":"text","production_date":"date","shift":"text","shift_start":"datetime","shift_end":"datetime","produced_units":"int","accepted_units":"int","rejected_units":"int","planned_downtime_min":"int","unplanned_downtime_min":"int"}, enums={"shift":("Day","Evening")}, refs={"line_id":"lines","equipment_id":"equipment","product_id":"products"}),
    "defects": Table("defect_id", {"defect_id":"text","batch_id":"text","category_id":"text","defective_units":"int"}, refs={"batch_id":"batches","category_id":"defect_categories"}),
    "deviations": Table("deviation_id", {"deviation_id":"text","batch_id":"text","category_id":"text","description":"text","severity":"text","discovered_date":"date","due_date":"date","resolved_date":"date","status":"text","owner_id":"text"}, nullable=("resolved_date",), enums={"severity":("Low","Medium","High"),"status":("Open","Investigating","Resolved")}, refs={"batch_id":"batches","category_id":"defect_categories","owner_id":"owners"}),
    "projects": Table("project_id", {"project_id":"text","project_name":"text","category":"text","owner_id":"text","planned_start":"date","planned_end":"date","actual_start":"date","actual_end":"date","status":"text"}, nullable=("actual_start","actual_end"), enums={"category":("Equipment","Digitalisation","Quality improvement","Process improvement"),"status":("Planned","Active","Completed")}, refs={"owner_id":"owners"}),
    "milestones": Table("milestone_id", {"milestone_id":"text","project_id":"text","milestone_name":"text","due_date":"date","completion_date":"date","status":"text"}, nullable=("completion_date",), enums={"status":("Open","Completed")}, refs={"project_id":"projects"}),
    "dependencies": Table("dependency_id", {"dependency_id":"text","project_id":"text","depends_on_project_id":"text"}, refs={"project_id":"projects","depends_on_project_id":"projects"}),
    "actions": Table("action_id", {"action_id":"text","project_id":"text","deviation_id":"text","action_type":"text","description":"text","owner_id":"text","created_date":"date","due_date":"date","completion_date":"date","status":"text"}, nullable=("project_id","deviation_id","completion_date"), enums={"action_type":("Engineering","Corrective"),"status":("Open","In progress","Completed")}, refs={"project_id":"projects","deviation_id":"deviations","owner_id":"owners"}),
}
