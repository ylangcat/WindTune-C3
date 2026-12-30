const docs=await eda.dmt_EditorControl.getAllDocuments();
return {docs: (docs||[]).map(d=>({uuid:d.uuid||d.documentUuid, name:d.name||d.title, type:d.type||d.documentType}))};
