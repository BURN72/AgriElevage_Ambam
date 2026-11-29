"""Génère le diagramme de classes (Graphviz). Usage : python3 gen_classes.py"""
import subprocess, os, html
here = os.path.dirname(os.path.abspath(__file__))
C = {
 'User': (['id: int','phone: str {unique}','email: str','password_hash: str','first_name: str','last_name: str','role: Role','is_active: bool','created_at: datetime'],
          ['authenticate(): Token','reset_password()']),
 'SellerProfile': (['farm_name: str','type: SellerType','locality: str','description: str','status: SellerStatus','validated_at: datetime'],['average_rating(): float']),
 'Category': (['name: str','slug: str','kind: CategoryKind'],[]),
 'Product': (['name: str','description: str','price: int (FCFA)','unit: Unit','quantity_available: decimal','locality: str','available_until: date','is_active: bool','is_hidden: bool'],
             ['is_available(): bool','decrease_stock(qty)','restore_stock(qty)']),
 'ProductImage': (['public_id: str','position: int'],[]),
 'Order': (['status: OrderStatus','total: int (FCFA)','mode: DeliveryMode','payment_method: PaymentMethod','delivery_address: str','created_at: datetime'],
           ['confirm()','prepare()','mark_ready()','mark_delivered()','cancel(reason)']),
 'OrderItem': (['quantity: decimal','unit_price: int'],['subtotal(): int']),
 'Payment': (['provider: str','operator: Operator','payer_phone: str','amount: int','commission: int','status: PaymentStatus','external_reference: str','raw_payload: json'],
             ['handle_webhook(payload)','refund()']),
 'Delivery': (['zone: str','fee: int','address: str','status: DeliveryStatus','estimated_date: date'],[]),
 'Review': (['rating: int (1 à 5)','comment: str','created_at: datetime'],[]),
 'Notification': (['channel: Channel','type: str','message: str','is_read: bool','sent_at: datetime'],[]),
 'Report': (['reason: str','status: ReportStatus','resolution: str'],[]),
 'AuditLog': (['action: str','target: str','details: str','created_at: datetime'],[]),
 'MarketPrice': (['reference_product: str','average_price: int','locality: str','date: date'],[]),
}
def label(n):
    a, m = C[n]
    e = html.escape
    rows = f'<TR><TD BGCOLOR="#1F5C3A"><FONT COLOR="white"><B>{n}</B></FONT></TD></TR>'
    rows += '<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + '<BR/>'.join('+ ' + e(x) for x in a) + '</TD></TR>'
    rows += '<TR><TD ALIGN="LEFT" BALIGN="LEFT">' + ('<BR/>'.join('+ ' + e(x) for x in m) if m else ' ') + '</TD></TR>'
    return f'<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" COLOR="#1F5C3A" BGCOLOR="#F4FAF6">{rows}</TABLE>>'
# (from, to, label, tail multiplicity, head multiplicity, kind)
E = [
 ('User','SellerProfile','possède','1','0..1','assoc'),
 ('User','Order','passe (acheteur)','1','0..*','assoc'),
 ('SellerProfile','Product','publie','1','0..*','assoc'),
 ('SellerProfile','Order','reçoit','1','0..*','assoc'),
 ('Category','Product','classe','1','0..*','assoc'),
 ('Category','Category','parent','0..1','0..*','assoc'),
 ('Product','ProductImage','illustre','1','0..5','comp'),
 ('Order','OrderItem','contient','1','1..*','comp'),
 ('Product','OrderItem','concerne','1','0..*','assoc'),
 ('Order','Payment','réglée par','1','0..1','assoc'),
 ('Order','Delivery','livrée par','1','0..1','assoc'),
 ('Order','Review','donne lieu à','1','0..1','assoc'),
 ('User','Notification','reçoit','1','0..*','assoc'),
 ('User','Report','signale','1','0..*','assoc'),
 ('Product','Report','visé par','1','0..*','assoc'),
 ('User','AuditLog','réalise','1','0..*','assoc'),
]
o = ['digraph G {','rankdir=LR; nodesep=0.5; ranksep=1.3; bgcolor="white"; splines=true;',
     'labelloc=t; fontsize=20; fontname="Helvetica-Bold"; label="Diagramme de classes : AgriElevage Ambam";',
     'node [shape=plaintext, fontname="Helvetica", fontsize=11]; edge [fontname="Helvetica", fontsize=10, color="#444444", labeldistance=2.2];']
for n in C: o.append(f'{n} [label={label(n)}];')
for a,b,l,t,h,k in E:
    arrow = 'arrowtail=diamond, dir=both, arrowhead=none' if k=='comp' else 'arrowhead=vee'
    o.append(f'{a} -> {b} [label="{l}", taillabel="{t}", headlabel="{h}", {arrow}];')
o.append('}')
p = os.path.join(here,'classes.dot'); open(p,'w',encoding='utf-8').write('\n'.join(o))
for fmt, extra in (('png',['-Gdpi=120']),('svg',[])):
    subprocess.run(['dot',f'-T{fmt}',*extra,p,'-o',os.path.join(here,'..','diagramme-de-classes.'+fmt)],check=True)
