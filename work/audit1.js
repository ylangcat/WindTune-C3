const proj = await eda.dmt_Project.getCurrentProjectInfo();
const schs = await eda.dmt_Schematic.getAllSchematicsInfo();
const pcbs = await eda.dmt_Pcb.getAllPcbsInfo().catch(e=>String(e));
return { proj: { uuid: proj.uuid, name: proj.name }, schs, pcbs };
