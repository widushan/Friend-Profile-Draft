import os, io, sys, json, math, random, urllib.request
from html import escape as e
from PIL import Image, ImageOps

USER = "LakshithaSankalpa"
TECH = {"Frontend":["React","Next.js","Vue","Nuxt","JavaScript","TypeScript","HTML","CSS"],
        "Backend":["PHP","Laravel","Java","Python","C",".NET"],
        "Tools":["Git","GitHub","MySQL"]}
BG,CARD,LINE,TXT,DIM,PINK,BLUE,GOLD="#0b0823","#151038","#3b2d7a","#eef","#a9a4d6","#e36bd8","#5ab8ff","#ffc46b"

def fetch():
    q='''query($u:String!){user(login:$u){avatarUrl(size:400) createdAt followers{totalCount}
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionLevel}}}}
    repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
    totalCount nodes{name stargazerCount languages(first:10){edges{size node{name}}}}}}}'''
    r=urllib.request.Request("https://api.github.com/graphql",json.dumps({"query":q,"variables":{"u":USER}}).encode(),
        {"Authorization":"bearer "+os.environ["GITHUB_TOKEN"]})
    return json.load(urllib.request.urlopen(r))["data"]["user"]

def t(x,y,s,size=14,fill=TXT,anchor="start",extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{e(str(s))}</text>'

def save(name,h,body,seed=1):
    random.seed(seed)
    stars="".join(f'<circle class="s" style="animation-delay:{random.random()*4:.1f}s" cx="{random.randint(5,895)}" cy="{random.randint(5,h-5)}" r="{random.choice([.6,.9,1.4])}" fill="#fff"/>' for _ in range(h//3))
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{h}" viewBox="0 0 900 {h}" font-family="Segoe UI,Arial,sans-serif">
<style>.s{{animation:tw 4s infinite}}@keyframes tw{{50%{{opacity:.15}}}}</style>
<defs><radialGradient id="p"><stop offset="0" stop-color="{PINK}" stop-opacity=".45"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
<radialGradient id="b"><stop offset="0" stop-color="{BLUE}" stop-opacity=".35"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
<radialGradient id="g"><stop offset="0" stop-color="#fff3d0"/><stop offset=".35" stop-color="{GOLD}" stop-opacity=".8"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient></defs>
<rect width="900" height="{h}" rx="16" fill="{BG}"/><ellipse cx="150" cy="{h*.7}" rx="300" ry="{h*.6}" fill="url(#p)"/>
<ellipse cx="720" cy="{h*.3}" rx="320" ry="{h*.6}" fill="url(#b)"/>{stars}{body}</svg>'''
    open(f"assets/{name}.svg","w").write(svg)

def ascii_art(url):
    src="photo.jpg" if os.path.exists("photo.jpg") else io.BytesIO(urllib.request.urlopen(url).read()) if url else None
    if src is None: return ["(avatar)"]
    im=ImageOps.autocontrast(Image.open(src).convert("L")).resize((60,34))
    ramp=" .:-=+*#%@"
    return ["".join(ramp[im.getpixel((x,y))*9//255] for x in range(60)) for y in range(34)]

def main(d):
    os.makedirs("assets",exist_ok=True)
    repos=d["repositories"]["nodes"]; cal=d["contributionsCollection"]["contributionCalendar"]
    stars=sum(r["stargazerCount"] for r in repos); since=d["createdAt"][:4]

    save("header",260,f'<circle cx="740" cy="130" r="120" fill="url(#g)"/><ellipse cx="740" cy="130" rx="140" ry="42" fill="none" stroke="{PINK}" transform="rotate(-20 740 130)"/><circle cx="90" cy="220" r="55" fill="#2a4a9c"/><circle cx="75" cy="205" r="30" fill="{BLUE}" opacity=".35"/>'
        +t(50,105,"Hi, I'm Lakshitha Sankalpa",40,extra='font-weight="700"')+t(52,145,"Full Stack Developer  •  Freelancer  •  Volunteer",18,BLUE),2)

    b=""
    for i,(n,label) in enumerate([(d["repositories"]["totalCount"],"PUBLIC REPOS"),(stars,"TOTAL STARS"),(d["followers"]["totalCount"],"FOLLOWERS"),(since,"ON GITHUB SINCE")]):
        x=20+i*218
        b+=f'<rect x="{x}" y="20" width="206" height="110" rx="12" fill="{CARD}" opacity=".9" stroke="{LINE}"/>'+t(x+103,75,n,34,GOLD,"middle")+t(x+103,108,label,12,DIM,"middle")
    save("cards",150,b,3)

    col={"NONE":"#1d1747","FIRST_QUARTILE":"#3f2b8f","SECOND_QUARTILE":"#7b3fc4","THIRD_QUARTILE":PINK,"FOURTH_QUARTILE":GOLD}
    b=t(24,34,"Contributions",18)+t(876,34,f'{cal["totalContributions"]:,} in the last year',14,DIM,"end")
    for x,w in enumerate(cal["weeks"]):
        for y,day in enumerate(w["contributionDays"]):
            b+=f'<rect x="{26+x*16}" y="{52+y*16}" width="13" height="13" rx="3" fill="{col[day["contributionLevel"]]}"/>'
    save("contrib",185,b,4)

    b="".join(t(20,32+i*11.5,l,10,"#cfc8ff",extra='font-family="monospace" xml:space="preserve" textLength="360"') for i,l in enumerate(ascii_art(d["avatarUrl"])))
    b+=t(420,42,"lakshitha@galaxy",18,GOLD,extra='font-family="monospace"')
    info=[("Role","Full Stack Developer"),("Work","Enrich Arcane (Pvt) Ltd"),("Building","Full-stack applications"),("Learning","Next, Vue, Nuxt, React"),("Freelance","Available"),("Location","Negombo, Sri Lanka"),("Also","Competitive programmer, volunteer"),("Web","lakshithasankalpa.com"),("Email","lakshithasankalpa356@gmail.com")]
    for i,(k,v) in enumerate(info):
        b+=t(420,85+i*34,k,14,PINK,extra='font-family="monospace"')+t(540,85+i*34,v,14,extra='font-family="monospace"')
    save("about",425,b,5)

    b=""; y=36
    for group,items in TECH.items():
        b+=t(24,y,group,16,GOLD); y+=14; x=24
        for s in items:
            w=len(s)*9+30
            b+=f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="16" fill="{CARD}" stroke="{PINK}"/>'+t(x+w/2,y+21,s,14,anchor="middle"); x+=w+10
        y+=64
    save("tech",y-10,b,6)

    sizes={}
    for r in repos:
        for x in r["languages"]["edges"]: sizes[x["node"]["name"]]=sizes.get(x["node"]["name"],0)+x["size"]
    total=sum(sizes.values()) or 1
    b=t(24,34,"Most used languages",18)
    for i,(n,s) in enumerate(sorted(sizes.items(),key=lambda a:-a[1])[:6]):
        yy=68+i*30; p=s/total
        b+=t(24,yy,n,14)+f'<rect x="170" y="{yy-11}" width="620" height="11" rx="5" fill="{CARD}"/><rect x="170" y="{yy-11}" width="{max(6,620*p):.0f}" height="11" rx="5" fill="{[PINK,BLUE,GOLD][i%3]}"/>'+t(876,yy,f"{p:.1%}",13,DIM,"end")
    save("languages",250,b,7)

    b=t(24,34,"Project Galaxy",18)+t(24,56,"Recently updated repositories in orbit",12,DIM)+'<circle cx="450" cy="240" r="80" fill="url(#g)"/>'
    for i,r in enumerate(repos[:6]):
        rx,ry=130+i*50,40+i*28; dur=24+i*9
        path=f"M{450-rx},240a{rx},{ry} 0 1,0 {2*rx},0a{rx},{ry} 0 1,0 {-2*rx},0"
        b+=f'<path d="{path}" fill="none" stroke="{LINE}"/><g><circle r="{9+i%3*3}" fill="{[BLUE,PINK,GOLD][i%3]}"/>'+t(0,28,r["name"][:22],12,anchor="middle")+f'<animateMotion dur="{dur}s" begin="-{i*7}s" repeatCount="indefinite" path="{path}"/></g>'
    save("orbit",470,b,8)

if __name__=="__main__":
    if "--demo" in sys.argv:  # sample numbers, only for a local layout test
        lv=["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"]
        main({"avatarUrl":None,"createdAt":"2020","followers":{"totalCount":10},"contributionsCollection":{"contributionCalendar":{"totalContributions":1000,"weeks":[{"contributionDays":[{"contributionLevel":random.choice(lv)} for _ in range(7)]} for _ in range(53)]}},
          "repositories":{"totalCount":6,"nodes":[{"name":f"sample-repo-{i}","stargazerCount":1,"languages":{"edges":[{"size":100-i*12,"node":{"name":n}}]}} for i,n in enumerate(["JavaScript","CSS","PHP","Java","HTML","Python"])]}})
    else: main(fetch())
