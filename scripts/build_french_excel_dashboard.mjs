import fs from 'fs/promises';
import path from 'path';
import { fileURLToPath } from 'url';
import { execFileSync } from 'child_process';
const { Workbook, SpreadsheetFile } = await import(process.env.ARTIFACT_TOOL_MODULE ?? '@oai/artifact-tool');

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = path.join(root, 'excel', 'french_data_exports');
const out = path.join(root, 'excel', 'french_financial_analytics_dashboard.xlsx');
const preview = path.join(root, 'excel', 'previews_french');
const printScript = path.join(root, 'scripts', 'configure_french_excel_print.ps1');
const executivePdf = path.join(root, 'excel', 'previews_french', 'Executive_Dashboard_print_preview.pdf');
const colors = { navy:'#233B50', blue:'#336B87', pale:'#EAF1F5', header:'#D9E5EC', text:'#233B50', white:'#FFFFFF', muted:'#5C6E79' };

function parseLine(line) {
  const cells=[]; let cur='', quoted=false;
  for (let i=0;i<line.length;i++) { const ch=line[i]; if (ch==='"') { if (quoted && line[i+1]==='"') {cur+='"'; i++;} else quoted=!quoted; } else if (ch===',' && !quoted) {cells.push(cur); cur='';} else cur+=ch; }
  cells.push(cur); return cells;
}
async function csv(name) {
  const raw=await fs.readFile(path.join(src, `${name}.csv`),'utf8');
  const lines=raw.trim().split(/\r?\n/); const headers=parseLine(lines[0]).map((h,i)=>i===0?h.replace(/^\uFEFF/,''):h);
  return lines.slice(1).filter(Boolean).map(line=>{const a=parseLine(line); const o={}; headers.forEach((h,i)=>o[h]=a[i]??''); return o;});
}
const data={}; for (const n of ['kpis','monthly_transactions','transaction_types','customer_segments','account_types','customer_activity','card_activity','top_merchants','loans','subscriptions']) data[n]=await csv(n);
const num=(v)=>{if(v===''||v==null)return null; const n=Number(v); return Number.isFinite(n)?n:v;}; const rows=(arr, cols)=>arr.map(r=>cols.map(c=>{const v=r[c]; if (['count','amount','balance','flow','principal','spend','income','rate','payment','score','age','frequency'].some(x=>c.toLowerCase().includes(x))) return num(v); return v;}));
const segmentBalanceMap=new Map(); for (const r of data.customer_activity) segmentBalanceMap.set(r.customer_segment,(segmentBalanceMap.get(r.customer_segment)||0)+num(r.balance_snapshot));
const segmentBalanceRows=[...segmentBalanceMap.entries()].sort((a,b)=>b[1]-a[1]).map(([segment,balance_snapshot])=>[segment,balance_snapshot]);

const wb=Workbook.create();
const colLetter=(n)=>{let s=''; while(n>0){const r=(n-1)%26; s=String.fromCharCode(65+r)+s; n=Math.floor((n-1)/26);} return s;};
function setup(sheet,title,subtitle,lastCol=10) {
  const end=colLetter(lastCol);
  sheet.showGridLines=false; sheet.getRange(`A1:${end}1`).format.rowHeight=8; sheet.getRange('A:A').format.columnWidth=2.83; sheet.getRange('B:Z').format.columnWidth=14.5; sheet.getRange('B:B').format.columnWidth=24;
  sheet.mergeCells(`B2:${end}2`); sheet.getRange('B2').values=[[title]]; sheet.getRange(`B2:${end}2`).format={font:{bold:true,size:16,color:colors.navy},horizontalAlignment:'left',verticalAlignment:'center',borders:{bottom:{style:'thin',color:colors.header}}}; sheet.getRange(`B2:${end}2`).format.rowHeight=24;
  sheet.mergeCells(`B3:${end}3`); sheet.getRange('B3').values=[[subtitle]]; sheet.getRange(`B3:${end}3`).format={font:{italic:true,size:10,color:colors.muted},horizontalAlignment:'left',verticalAlignment:'center'}; sheet.getRange(`B3:${end}3`).format.rowHeight=18;
}
function header(sheet, range) { const r=sheet.getRange(range); r.format={fill:colors.navy,font:{bold:true,color:colors.white,size:10},horizontalAlignment:'center',verticalAlignment:'center',wrapText:true}; r.format.rowHeight=24; }
function body(sheet, range) { sheet.getRange(range).format={font:{color:colors.text,size:10},verticalAlignment:'center'}; }
function section(sheet,row,endCol,text) { sheet.mergeCells(`B${row}:${endCol}${row}`); sheet.getRange(`B${row}:${endCol}${row}`).values=[[text]]; sheet.getRange(`B${row}:${endCol}${row}`).format={font:{bold:true,size:12,color:colors.navy},horizontalAlignment:'left',verticalAlignment:'center'}; sheet.getRange(`B${row}:${endCol}${row}`).format.rowHeight=20; }
function widths(sheet, spec) { for (const [range,width] of Object.entries(spec)) sheet.getRange(range).format.columnWidth=width; }
function table(sheet, start, headers, values, name) {
  const endCol=String.fromCharCode(65+start.col+headers.length); const endRow=start.row+values.length;
  const range=`${String.fromCharCode(65+start.col)}${start.row}:${String.fromCharCode(65+start.col+headers.length-1)}${endRow}`;
  sheet.getRange(`${String.fromCharCode(65+start.col)}${start.row}:${String.fromCharCode(65+start.col+headers.length-1)}${start.row}`).values=[headers];
  if (values.length) sheet.getRange(`${String.fromCharCode(65+start.col)}${start.row+1}:${String.fromCharCode(65+start.col+headers.length-1)}${endRow}`).values=values;
  header(sheet, `${String.fromCharCode(65+start.col)}${start.row}:${String.fromCharCode(65+start.col+headers.length-1)}${start.row}`); body(sheet, `${String.fromCharCode(65+start.col)}${start.row+1}:${String.fromCharCode(65+start.col+headers.length-1)}${endRow}`);
  try { sheet.tables.add(range,true,name); } catch {}
  return {range, endRow};
}
function euro(sheet, range) { sheet.getRange(range).format.numberFormat='€#,##0.00;[Red]-€#,##0.00'; }
function integer(sheet, range) { sheet.getRange(range).format.numberFormat='#,##0'; }
function pct(sheet, range) { sheet.getRange(range).format.numberFormat='0.0%'; }
function chart(sheet,type,range,pos,title,axisTitles={},options={}) { try { const source=Array.isArray(range) ? range.map(r=>typeof r==='string' ? sheet.getRange(r) : r) : sheet.getRange(range); const c=sheet.charts.add(type,source); c.titleText=title; c.titleTextStyle.fontSize=11; c.titleTextStyle.typeface='Helvetica Neue'; c.hasLegend=false; const xAxis={axisType:'textAxis',textStyle:{typeface:'Helvetica Neue',fontSize:type==='line'?8:9}}; if(type==='line') xAxis.tickLabelInterval=3; const yAxis={textStyle:{typeface:'Helvetica Neue',fontSize:9}}; if(axisTitles.x) xAxis.title={text:axisTitles.x,textStyle:{fontSize:9}}; if(axisTitles.y) yAxis.title={text:axisTitles.y,textStyle:{fontSize:9}}; if(options.valueAxisFormat) xAxis.numberFormatCode=options.valueAxisFormat; c.xAxis=xAxis; c.yAxis=yAxis; if(options.direction) { c.barOptions.direction=options.direction; c.barOptions.grouping='clustered'; c.barOptions.gapWidth=options.gapWidth??80; } c.setPosition(pos[0],pos[1],pos[2],pos[3]); try { for (const series of c.series.items) series.line={fill:colors.blue,style:'solid',width:2}; } catch {} } catch(e) { console.warn('chart',title,e.message); } }
function horizontalBar(sheet,categories,values,pos,title) { try { const c=sheet.charts.add('bar',{title,titleTextStyle:{fontSize:11,typeface:'Helvetica Neue'},categories,series:[{name:'Balance snapshot (EUR)',values}],hasLegend:false,barOptions:{direction:'bar',grouping:'clustered',gapWidth:80},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'€#,##0',textStyle:{fontSize:8}},from:{row:24,col:7},extent:{widthPx:620,heightPx:260}}); c.xAxis={numberFormatCode:'€#,##0',textStyle:{typeface:'Helvetica Neue',fontSize:9},title:{text:'Balance snapshot (EUR)',textStyle:{fontSize:9}}}; c.yAxis={textStyle:{typeface:'Helvetica Neue',fontSize:9}}; c.setPosition(pos[0],pos[1],pos[2],pos[3]); } catch(e) { console.warn('chart',title,e.message); } }
function mergeNoteRows(sheet,start,end) { for (let r=start;r<=end;r++) { try { sheet.mergeCells(`B${r}:G${r}`); } catch {} } }

// Executive Dashboard
let execSheet; let s=execSheet=wb.worksheets.add('Executive Dashboard'); setup(s,'French Retail Banking | Executive Dashboard','PostgreSQL aggregate snapshot · 28 Dec 2023–27 Dec 2026 · EUR',12);
const k=data.kpis[0]; const vals=[num(k.customer_count),num(k.account_count),num(k.account_balance_snapshot),num(k.loan_principal),num(k.transaction_volume),num(k.signed_transaction_flow),num(k.card_payment_count)/num(k.transaction_volume),num(k.active_customer_count),num(k.loan_outstanding_snapshot),num(k.card_count),num(k.fee_event_count),'EUR'];
const labels=['Customer count','Account count','Balance snapshot','Loan principal','Transaction volume','Signed transaction flow','Card-payment rate','Active customers','Loan outstanding','Card count','Fee events','Currency'];
const fmt=[integer,euro,euro,integer,euro,pct,integer,euro,integer,integer,()=>{}];
for (let i=0;i<12;i++) { const row=i<6?5:9; const valueRow=row+1; const start=2+(i%6)*2; const a=colLetter(start), b=colLetter(start+1); s.mergeCells(`${a}${row}:${b}${row}`); s.mergeCells(`${a}${valueRow}:${b}${valueRow}`); s.getRange(`${a}${row}`).values=[[labels[i]]]; s.getRange(`${a}${valueRow}`).values=[[vals[i]]]; header(s,`${a}${row}:${b}${row}`); s.getRange(`${a}${valueRow}:${b}${valueRow}`).format={fill:colors.pale,font:{bold:true,size:12,color:colors.navy},horizontalAlignment:'center',verticalAlignment:'center'}; s.getRange(`${a}${valueRow}:${b}${valueRow}`).format.rowHeight=32; }
integer(s,'B6:C6'); integer(s,'D6:E6'); euro(s,'F6:G6'); euro(s,'H6:I6'); integer(s,'J6:K6'); euro(s,'L6:M6');
pct(s,'B10:C10'); integer(s,'D10:E10'); euro(s,'F10:G10'); integer(s,'H10:I10'); integer(s,'J10:K10');
section(s,14,'G','Key observations');
s.getRange('B15:G19').values=[['• Account balance is a current-balance snapshot, not revenue.','','','','',''],['• Transaction amount is a signed account flow; it is not bank income.','','','','',''],['• Loan principal and outstanding balance are portfolio measures, not profit.','','','','',''],['• Card-payment activity is spending flow; no fraud label is present in this dataset.','','','','',''],['• Fee/rejection-fee events are retained; some are rejected postings and may not change balance snapshots.','','','','','']];
s.getRange('B15:G19').format={font:{color:colors.text,size:10},wrapText:true}; mergeNoteRows(s,15,19);
s.getRange('B21:G22').values=[['Monthly detail is available on the Transaction Analysis worksheet.','','','','',''],['Charts use separate count and EUR units. Outgoing transaction values are negative.','','','','','']]; s.getRange('B21:G22').format={font:{italic:true,color:colors.muted,size:10},wrapText:true}; mergeNoteRows(s,21,22); widths(s,{'B:M':15,'B:B':18,'C:C':18});

// Customer
s=wb.worksheets.add('Customer Analysis'); setup(s,'Customer Analysis','Customer segments and independently aggregated activity indicators',11); 
table(s,{row:5,col:1},['Segment','Profile','Customers','Average age','Avg financial score','Avg monthly income'],rows(data.customer_segments,['customer_segment','profile','customer_count','average_age','average_financial_score','average_monthly_income']),'CustSegments'); integer(s,'D6:D15'); s.getRange('E6:F15').format.numberFormat='0.0'; euro(s,'G6:G15');
chart(s,'bar',[s.getRange('B5:B15'),s.getRange('D5:D15')],['B18','L30'],'Customers by segment',{y:'Customers'});
section(s,33,'I','Activity scorecard (facts aggregated independently before combination)'); widths(s,{'B:B':16,'C:C':18,'D:I':16});
table(s,{row:35,col:1},['Segment','Profile','Customers','Accounts','Balance snapshot','Transactions','Signed flow','Cards'],rows(data.customer_activity,['customer_segment','profile','customer_count','account_count','balance_snapshot','transaction_count','signed_flow','card_count']),'CustActivity'); integer(s,'D36:E45'); integer(s,'G36:G45'); integer(s,'I36:I45'); euro(s,'F36:F45'); euro(s,'H36:H45');

// Accounts
s=wb.worksheets.add('Account Analysis'); setup(s,'Account Analysis','Account mix and current-balance snapshots · EUR',11);
table(s,{row:5,col:1},['Account type','Status','Accounts','Balance snapshot','Average balance'],rows(data.account_types,['account_type','status','account_count','balance_snapshot','average_balance']),'AccountTypes'); integer(s,'D6:D14'); euro(s,'E6:F14');
chart(s,'bar',[s.getRange('B5:B14'),s.getRange('E5:E14')],['B17','L30'],'Balance snapshot by account type (EUR)',{y:'Balance snapshot (EUR)'});
section(s,33,'G','Interpretation'); s.getRange('B34:G36').values=[['Current balance is a point-in-time account measure.','','','','',''],['It should not be described as revenue, profit, or margin.','','','','',''],['Account-level combinations use the account grain and avoid transaction fan-out.','','','','','']]; s.getRange('B34:G36').format={font:{color:colors.text,size:10},wrapText:true}; mergeNoteRows(s,34,36); widths(s,{'B:B':20,'C:C':16,'D:F':18});

// Transactions
s=wb.worksheets.add('Transaction Analysis'); setup(s,'Transaction Analysis','Monthly transaction volume and signed flow · EUR',11);
const txSheet=s; table(s,{row:5,col:1},['Month','Transactions','Signed flow','Average amount','Incoming count','Incoming amount','Outgoing count','Outgoing amount'],data.monthly_transactions.map(r=>[r.month.slice(0,7),num(r.transaction_count),num(r.signed_flow),num(r.average_amount),num(r.incoming_count),num(r.incoming_amount),num(r.outgoing_count),num(r.outgoing_amount)]),'MonthlyTransactions'); integer(s,'C6:C42'); euro(s,'D6:E42'); integer(s,'F6:F42'); euro(s,'G6:G42'); integer(s,'H6:H42'); euro(s,'I6:I42');
section(s,45,'I','Monthly transaction volume'); chart(s,'line',[s.getRange('B5:B42'),s.getRange('C5:C42')],['B47','L59'],'Monthly transaction volume (count)',{x:'Month',y:'Transactions'});
section(s,62,'I','Monthly signed transaction flow'); chart(s,'line',[s.getRange('B5:B42'),s.getRange('D5:D42')],['B64','L76'],'Monthly signed transaction flow (EUR; outgoing values are negative)',{x:'Month',y:'Signed flow (EUR)'});
section(s,79,'F','Transaction type and channel'); table(s,{row:81,col:1},['Transaction type','Channel','Transactions','Signed flow','Average amount'],rows(data.transaction_types,['transaction_type','payment_channel','transaction_count','signed_flow','average_amount']),'TransactionTypes'); integer(s,'D82:D89'); euro(s,'E82:F89'); widths(s,{'B:B':20,'C:C':18,'D:I':17,'J:L':12});
chart(execSheet,'line',[txSheet.getRange('B5:B42'),txSheet.getRange('C5:C42')],['H14','M24'],'Monthly transaction volume (count)',{x:'Month',y:'Transactions'});
chart(execSheet,'line',[txSheet.getRange('B5:B42'),txSheet.getRange('D5:D42')],['B25','G35'],'Monthly signed transaction flow (EUR; outgoing values are negative)',{x:'Month',y:'Signed flow (EUR)'});
horizontalBar(execSheet,segmentBalanceRows.map(r=>r[0]),segmentBalanceRows.map(r=>r[1]),['H25','M35'],'Account Balance by Customer Segment');

// Cards
s=wb.worksheets.add('Card Analysis'); setup(s,'Card Analysis','Card-payment activity and merchant spending flow · EUR',11);
table(s,{row:5,col:1},['Transaction type','Channel','Transactions','Absolute spend','Average spend'],rows(data.card_activity,['transaction_type','payment_channel','transaction_count','absolute_spend','average_spend']),'CardActivity'); integer(s,'D6:D8'); euro(s,'E6:F8');
chart(s,'bar',[s.getRange('C5:C8'),s.getRange('E5:E8')],['B11','L24'],'Card-payment absolute spend by channel (EUR)',{y:'Absolute spend (EUR)'});
section(s,27,'F','Top merchant labels (card-payment transactions)'); table(s,{row:29,col:1},['Merchant','Category','Transactions','Absolute spend'],rows(data.top_merchants,['merchant_name','merchant_category','transaction_count','absolute_spend']),'TopMerchants'); integer(s,'D30:D49'); euro(s,'E30:E49');
chart(s,'bar',[s.getRange('B29:B39'),s.getRange('E29:E39')],['B52','L65'],'Top merchant labels by absolute spend (EUR)',{y:'Absolute spend (EUR)'});
s.getRange('B68:G70').values=[['Card-payment transactions are spending flows, not confirmed fraud.','','','','',''],['No fraud label is present in the French source tables.','','','','',''],['Absolute spend is used for magnitude; signed flow remains available in Transaction Analysis.','','','','','']]; s.getRange('B68:G70').format={font:{color:colors.text,size:10},wrapText:true}; mergeNoteRows(s,68,70); s.getRange('B68:G70').format.rowHeight=18;

// Loans
s=wb.worksheets.add('Loan Analysis'); setup(s,'Loan Analysis','Loan portfolio composition · EUR',11);
table(s,{row:5,col:1},['Loan type','Status','Loans','Principal','Outstanding balance snapshot','Avg annual rate','Avg monthly payment'],rows(data.loans,['loan_type','status','loan_count','principal','outstanding_balance_snapshot','average_annual_rate','average_monthly_payment']),'LoanPortfolio'); integer(s,'D6:D14'); euro(s,'E6:F14'); s.getRange('G6:G14').format.numberFormat='0.00%'; euro(s,'H6:H14');
chart(s,'bar',[s.getRange('B5:B14'),s.getRange('E5:E14')],['B17','L30'],'Loan principal by type (EUR)',{y:'Principal (EUR)'});
s.getRange('B33:G36').values=[['Loan principal and outstanding balance are portfolio measures, not lending income or profit.','','','','',''],['The source has loans but no separate loan-payment table.','','','','',''],['Repayment behaviour is therefore assessed only through available loan fields, not payment history.','','','','',''],['No branch dimension exists in the French dataset.','','','','','']]; s.getRange('B33:G36').format={font:{color:colors.text,size:10},wrapText:true}; mergeNoteRows(s,33,36); s.getRange('B33:G36').format.rowHeight=18;

// Subscriptions
s=wb.worksheets.add('Subscription Analysis'); setup(s,'Subscription Analysis','Recurring subscription portfolio · EUR',11);
table(s,{row:5,col:1},['Category','Subcategory','Status','Subscriptions','Recurring amount','Avg frequency months'],rows(data.subscriptions,['category','subcategory','status','subscription_count','recurring_amount','average_frequency_months']),'Subscriptions'); integer(s,'E6:E36'); euro(s,'F6:F36'); s.getRange('G6:G36').format.numberFormat='0.0';
chart(s,'bar',[s.getRange('B5:B36'),s.getRange('F5:F36')],['B39','L52'],'Recurring subscription amount by category (EUR)',{y:'Recurring amount (EUR)'});
s.getRange('B55:G58').values=[['Subscription amount is a recurring charge measure, not bank revenue.','','','','',''],['Amounts are preserved as generated; frequency_months describes billing cadence.','','','','',''],['The source contains no support-ticket or branch entities.','','','','',''],['All monetary measures in this workbook are labelled EUR.','','','','','']]; s.getRange('B55:G58').format={font:{color:colors.text,size:10},wrapText:true}; mergeNoteRows(s,55,58); s.getRange('B55:G58').format.rowHeight=18;

// Definitions / dictionary
s=wb.worksheets.add('KPI Definitions'); setup(s,'KPI Definitions & Data Dictionary','Transparent metric logic, source tables and limitations',10);
const defs=[
 ['Metric','Value','Formula / method','Source tables','Limitation'],
 ['Customer count',num(k.customer_count),'COUNT(*)','customers','Synthetic customer records'],
 ['Account count',num(k.account_count),'COUNT(*)','accounts','Account records'],
 ['Balance snapshot',num(k.account_balance_snapshot),'SUM(accounts.current_balance)','accounts','Snapshot; not revenue or profit'],
 ['Loan principal',num(k.loan_principal),'SUM(loans.principal)','loans','Portfolio measure; not profit'],
 ['Transaction volume',num(k.transaction_volume),'COUNT(*)','transactions','Signed transaction rows'],
 ['Signed transaction flow',num(k.signed_transaction_flow),'SUM(transactions.amount)','transactions','Flow; not bank revenue'],
 ['Card-payment rate',num(k.card_payment_count)/num(k.transaction_volume),'COUNT(transaction_type LIKE card_payment%)/COUNT(*)','transactions','No fraud label'],
 ['Active customers',num(k.active_customer_count),'COUNT(DISTINCT transactions.customer_id)','transactions','At least one transaction'],
 ['Loan outstanding snapshot',num(k.loan_outstanding_snapshot),'SUM(loans.outstanding_balance)','loans','Current portfolio snapshot'],
 ['Fee events',num(k.fee_event_count),"COUNT(transaction_type IN ('fee','rejection_fee'))",'transactions','Rejected postings may not change balance'],
];
table(s,{row:5,col:1},defs[0],defs.slice(1),'KPIDefinitions'); integer(s,'C6:C7'); integer(s,'C10:C10'); integer(s,'C13:C13'); integer(s,'C15:C15'); euro(s,'C8:C9'); euro(s,'C11:C11'); pct(s,'C12'); euro(s,'C14:C14'); widths(s,{'B:B':24,'C:C':18,'D:D':38,'E:E':24,'F:F':38});
section(s,20,'E','Relevant French fields');
table(s,{row:22,col:1},['Table','Field','Type','Meaning / limitation'],[
 ['customers','customer_id','text','Primary key'],['customers','customer_segment','text','Generated segment'],['accounts','current_balance','numeric','Current balance snapshot'],['transactions','transaction_timestamp','timestamp','Transaction event time'],['transactions','amount','numeric','Signed transaction amount'],['transactions','transaction_type','text','Generated transaction category'],['transactions','balance_after_transaction','numeric','Generated account balance field; fee semantics documented'],['loans','principal','numeric','Loan portfolio principal'],['loans','outstanding_balance','numeric','Outstanding portfolio snapshot'],['subscriptions','amount','numeric','Recurring subscription amount'],['cards','account_id','text','Card-to-account relationship'],['merchants','merchant_id','text','Merchant catalogue key']],'FrenchDictionary');
s.getRange('B38:G43').values=[['Dataset limitations','','','','',''],['EUR is the generated/source reporting currency.','','','','',''],['No branches, employees, support tickets or separate loan-payment table are available.','','','','',''],['The workbook uses PostgreSQL aggregates and does not contain the full 4.7M-row transactions fact.','','','','',''],['Power Query scripts are provided separately; credentials are not embedded.','','','','',''],['Refresh through Excel/Power Query was not automated in this build.','','','','','']]; s.getRange('B38:G43').format={font:{color:colors.text,size:10},wrapText:true}; mergeNoteRows(s,38,43); s.getRange('B38:G43').format.rowHeight=18;

for (const sh of wb.worksheets.items) { sh.freezePanes.freezeRows(5); }
wb.recalculate();
await fs.mkdir(preview,{recursive:true});
for (const sh of wb.worksheets.items) { const img=await wb.render({sheetName:sh.name,autoCrop:'all',scale:1,format:'png'}); await fs.writeFile(path.join(preview,`${sh.name.replaceAll(' ','_')}.png`),Buffer.from(await img.arrayBuffer())); }
await SpreadsheetFile.exportXlsx(wb).then(async blob=>fs.writeFile(out,Buffer.from(blob.data)));
try { execFileSync('powershell.exe',['-NoProfile','-ExecutionPolicy','Bypass','-File',printScript,'-WorkbookPath',out,'-ExecutivePdfPath',executivePdf],{stdio:'inherit'}); } catch (e) { console.warn(`Excel print configuration/PDF preview was not generated: ${e.message}`); }
console.log(`Wrote ${out}`);
