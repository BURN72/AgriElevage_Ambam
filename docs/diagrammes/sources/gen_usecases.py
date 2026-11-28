"""Génère les diagrammes de cas d'utilisation (Graphviz). Usage : python3 gen_usecases.py"""
import subprocess, os
here = os.path.dirname(os.path.abspath(__file__))
def actor(i, label, ext=False):
    if ext:  # système externe : rectangle aux coins arrondis avec le stéréotype «system»
        return (f'{i} [shape=box, style="rounded,filled", fillcolor="#F2F2F2", color="#5A5A5A", penwidth=1.6, '
                f'fontsize=12, margin="0.25,0.15", label=<«system»<BR/><B>{label}</B>>];')
    return (f'{i} [shape=none, imagescale=true, width=0.55, height=0.85, fixedsize=true, image="acteur.png", '
            f'label="", xlabel="{label}", fontsize=13];')
def build(name, title, actors_l, actors_r, ucs, links, includes=(), extends=(), generalizations=()):
    o = ['digraph G {', 'rankdir=LR; splines=true; nodesep=0.3; ranksep=2.2; newrank=true; bgcolor="white";',
         f'labelloc=t; label="{title}"; fontsize=18; fontname="Helvetica-Bold";',
         'node [fontname="Helvetica"]; edge [fontname="Helvetica", fontsize=10];']
    for i, l in actors_l: o.append(actor(i, l))
    for i, l in actors_r: o.append(actor(i, l, True))
    o.append('subgraph cluster_sys { label="Système AgriElevage Ambam"; fontsize=14; style="rounded"; color="#1F5C3A"; penwidth=2;')
    for i, l in ucs:
        o.append(f'{i} [shape=ellipse, style=filled, fillcolor="#E8F3EC", color="#1F5C3A", fontsize=11, label="{l}"];')
    o.append('}')
    o.append('{rank=same; ' + ' '.join(i for i,_ in ucs) + ';}')
    for a, u in links: o.append(f'{a} -> {u} [dir=none, color="#444444"];')
    for a, b in includes: o.append(f'{a} -> {b} [style=dashed, label="«include»", arrowhead=open, constraint=false];')
    for a, b in extends: o.append(f'{a} -> {b} [style=dashed, label="«extend»", arrowhead=open, constraint=false];')
    for a, b in generalizations: o.append(f'{a} -> {b} [arrowhead=empty, color="#1F5C3A", penwidth=1.5, constraint=false];')
    o.append('}')
    p = os.path.join(here, name + '.dot'); open(p, 'w', encoding='utf-8').write('\n'.join(o))
    out = os.path.join(here, '..', name)
    for fmt, extra in (('png', ['-Gdpi=130']), ('svg', [])):
        subprocess.run(['dot', f'-T{fmt}', *extra, p, '-o', f'{out}.{fmt}'], check=True, cwd=here)

build('uc-visiteur-acheteur', "Cas d'utilisation : visiteur et acheteur",
  [('v','Visiteur'), ('a','Acheteur')], [('pay','CamPay (Mobile Money)'), ('sms','Service SMS Orange')],
  [('u1','Consulter le catalogue'),('u2','Rechercher et filtrer'),('u3','Consulter une fiche produit\\net le profil du vendeur'),
   ('u4','Créer un compte'),('u5','Se connecter'),('u6','Gérer le panier'),('u7','Passer une commande'),
   ('u8','Choisir retrait ou livraison'),('u9','Payer par Mobile Money'),('u10','Choisir le paiement\\nà la livraison'),
   ('u11','Suivre ses commandes'),('u12','Annuler une commande'),('u13','Noter un vendeur'),
   ('u14','Signaler une annonce\\nou un vendeur'),('u15','Télécharger un reçu')],
  [('v','u1'),('v','u3'),('v','u4'),('a','u5'),('a','u6'),('a','u7'),('a','u11'),('a','u12'),('a','u13'),('a','u14'),('a','u15'),
   ('u9','pay'),('u7','sms'),('u11','sms')],
  includes=[('u7','u8'),('u7','u6')], extends=[('u2','u1'),('u9','u7'),('u10','u7')],
  generalizations=[('a','v')])

build('uc-vendeur', "Cas d'utilisation : vendeur",
  [('s','Vendeur')], [('sms','Service SMS Orange'),('cld','Cloudinary (images)')],
  [('u1','Se connecter'),('u2','Créer son profil vendeur'),('u3','Publier un produit'),('u4','Ajouter des photos'),
   ('u5','Modifier, désactiver ou\\nsupprimer un produit'),('u6','Gérer le stock'),('u7','Traiter les commandes\\n(confirmer, préparer, marquer prête)'),
   ('u8','Annuler une commande\\navec un motif'),('u9','Confirmer un paiement\\nà la livraison'),('u10','Consulter le tableau de bord'),
   ('u11','Recevoir une alerte de stock'),('u12','Exporter ses ventes (CSV)'),('u13','Consulter les avis reçus')],
  [('s','u1'),('s','u2'),('s','u3'),('s','u5'),('s','u6'),('s','u7'),('s','u8'),('s','u9'),('s','u10'),('s','u12'),('s','u13'),
   ('u7','sms'),('u4','cld')],
  includes=[('u3','u4'),('u3','u1')], extends=[('u11','u10'),('u8','u7')])

build('uc-administrateur', "Cas d'utilisation : administrateur",
  [('ad','Administrateur')], [('pay','CamPay (Mobile Money)'),('sms','Service SMS Orange')],
  [('u1','Se connecter'),('u2','Valider, rejeter ou\\nsuspendre un vendeur'),('u3','Masquer ou rétablir\\nune annonce'),
   ('u4','Traiter et clôturer\\nun signalement'),('u5','Déclencher un remboursement'),('u6',"Enregistrer l'action\\ndans le journal d'audit"),
   ('u7',"Consulter le journal d'audit")],
  [('ad','u1'),('ad','u2'),('ad','u3'),('ad','u4'),('ad','u5'),('ad','u7'),('u5','pay'),('u2','sms')],
  includes=[('u2','u6'),('u3','u6'),('u5','u6'),('u4','u6')])
