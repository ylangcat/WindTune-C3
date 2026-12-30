const protoKeys = [];
let o = eda.sch_SourceDrc;
while (o && o !== Object.prototype) { protoKeys.push(...Object.getOwnPropertyNames(o)); o = Object.getPrototypeOf(o); }
return { hasCheck: typeof eda.sch_SourceDrc.check, names: [...new Set(protoKeys)].filter(k=>k!=='constructor') };
