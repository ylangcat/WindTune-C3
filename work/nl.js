const t = String(await eda.sch_Netlist.getNetlist('Protel2'));
const i = t.indexOf('(\r\n');
const tail = i>=0 ? t.slice(i) : t;
return tail.split('\r\n').filter(l=>l.includes('RGB_DATA')||l.includes('VBAT_SENSE')||l.includes('SDA')||l.includes('GPIO3')||l.includes('GPIO1')).join(' | ');
