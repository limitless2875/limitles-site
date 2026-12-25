import certifi
import os
_ca=os.environ.get("SSL_CERT_FILE",certifi.where())
certifi.where=lambda:_ca
import asyncio,edge_tts,sys,json
L=["Regardez-la bien. Dans deux secondes, elle sera déjà loin.",
"Voici la Porsche 911 G T 3 R S.","Une voiture de course…","avec une plaque d'immatriculation !",
"À l'arrière : pas de turbo.","Moteur six cylindres, à plat.","Quatre litres.","Atmosphérique.","Cinq cent vingt chevaux !",
"Et regardez le compteur !","Ça monte… ça monte… ça monte !","Neuf mille tours par minute !",
"Le zéro à cent ?","Trois secondes deux.","Et en pointe : trois cent douze kilomètres heure !",
"En montagne, elle ne roule pas…","Elle attaque !","On freine tard.","On plonge à la corde.","Et ça ressort comme une balle !",
"Et quand la nuit tombe…","elle ne ralentit pas.",
"L'aileron n'est pas là pour faire joli.","Plus on va vite,","plus il la plaque au sol.",
"Du carbone, partout.","Mille quatre cent trente kilos,","avec le pack Vaïssach.",
"Au Nürburgring,","elle a avalé la boucle nord","en six minutes, cinquante-six secondes et quatre dixièmes !",
"Et le plus fou dans tout ça ?","Le lendemain matin,","vous pouvez aller chercher le pain avec.",
"Porsche 911.","G T 3 R S."]
async def one(v,i,t,rate,pitch):
    for k in range(4):
        try: await edge_tts.Communicate(t,v,rate=rate,pitch=pitch).save(f'ev2/{v}_{i:02d}.mp3');return
        except Exception as e: err=e;await asyncio.sleep(1+k)
    print('FAIL',v,i,err)
async def main():
    S=asyncio.Semaphore(4)
    async def g(*a):
        async with S: await one(*a)
    await asyncio.gather(*[g(v,i,t,r,p) for v,r,p in(('fr-FR-RemyMultilingualNeural','+8%','+0Hz'),) for i,t in enumerate(L) if len(sys.argv)<2 or str(i) in sys.argv[1:]])
if __name__=='__main__': asyncio.run(main())
