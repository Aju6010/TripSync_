"""Build an editable, UI-aligned TripSync project presentation."""
from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "TripSync_Project_Presentation.pptx"
HERO = ROOT / "frontend" / "landing-munnar.webp"
HERO_PNG = ROOT / "docs" / "tripsync_cover_art.png"
SW, SH = 13.333, 7.5

# Matches frontend/styles.css: warm coral, cream, ink and bright yellow.
INK = RGBColor(33, 25, 21)
PAPER = RGBColor(255, 241, 219)
SURFACE = RGBColor(255, 248, 235)
CORAL = RGBColor(240, 151, 129)
RED = RGBColor(221, 71, 56)
YELLOW = RGBColor(255, 224, 80)
MINT = RGBColor(157, 216, 185)
BLUE = RGBColor(169, 178, 255)
MUTED = RGBColor(104, 75, 62)
LINE = RGBColor(220, 183, 162)
WHITE = RGBColor(255, 255, 255)
FONT = "Arial"


def inch(v): return Inches(v)


def bg(slide, color=PAPER):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def shape(slide, x, y, w, h, fill, line=None, rounded=True, kind=None):
    shp = slide.shapes.add_shape(kind or (MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE), inch(x), inch(y), inch(w), inch(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line or fill; shp.line.width = Pt(1)
    if rounded:
        try: shp.adjustments[0] = 0.09
        except (ValueError, IndexError): pass
    return shp


def text(slide, x, y, w, h, value, size=14, color=INK, bold=False,
         align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE, italic=False,
         margin=0.04, font=FONT):
    size = round(float(size) * 2) / 2  # keep PowerPoint font sizes on a consistent half-point grid
    box = slide.shapes.add_textbox(inch(x), inch(y), inch(w), inch(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    tf.margin_left = inch(margin); tf.margin_right = inch(margin)
    tf.margin_top = inch(margin); tf.margin_bottom = inch(margin)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align; p.space_after = Pt(0); p.text = str(value)
    for r in p.runs:
        r.font.name = font; r.font.size = Pt(size); r.font.bold = bold
        r.font.italic = italic; r.font.color.rgb = color
    return box


def rule(slide, x1, y1, x2, y2, color=LINE, width=1.1):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, inch(x1), inch(y1), inch(x2), inch(y2))
    c.line.color.rgb = color; c.line.width = Pt(width); return c


def pill(slide, x, y, w, label, fill=YELLOW, color=INK, size=9):
    shape(slide, x, y, w, .32, fill, rounded=True)
    text(slide, x+.06, y+.01, w-.12, .27, label, size, color, True, PP_ALIGN.CENTER, margin=0)


def card(slide, x, y, w, h, title, body, accent=RED, fill=SURFACE,
         title_size=15, body_size=11.5):
    shape(slide, x, y, w, h, fill, INK)
    shape(slide, x, y, .075, h, accent, accent, rounded=False)
    if h < .9:
        text(slide, x+.2, y+.07, w-.38, .22, title, title_size, INK, True, valign=MSO_ANCHOR.TOP)
        text(slide, x+.2, y+.31, w-.4, max(.12, h-.36), body, body_size, MUTED, valign=MSO_ANCHOR.TOP)
    else:
        text(slide, x+.2, y+.13, w-.38, .42, title, title_size, INK, True, valign=MSO_ANCHOR.TOP)
        text(slide, x+.2, y+.61, w-.4, h-.72, body, body_size, MUTED, valign=MSO_ANCHOR.TOP)


def note(slide, content):
    slide.notes_slide.notes_text_frame.text = content


def header(slide, n, section, title, subtitle=""):
    bg(slide)
    shape(slide, .55, .34, .31, .31, YELLOW, INK, rounded=True, kind=MSO_SHAPE.OVAL)
    text(slide, .97, .34, 1.6, .3, "TripSync", 12, INK, True, margin=0)
    text(slide, 9.0, .36, 3.72, .24, section.upper(), 9, RED, True, PP_ALIGN.RIGHT, margin=0)
    text(slide, .68, .91, 11.95, .54, title, 24, INK, True, valign=MSO_ANCHOR.TOP, margin=0)
    if subtitle: text(slide, .70, 1.52, 11.9, .42, subtitle, 11.5, MUTED, valign=MSO_ANCHOR.TOP, margin=0)
    rule(slide, .67, 6.91, 12.68, 6.91, LINE, .7)
    text(slide, .68, 7.02, 8.0, .20, "TRIPSYNC  |  GROUP TRAVEL PLANNING", 8, MUTED, True, margin=0)
    text(slide, 11.8, 7.0, .86, .2, f"{n:02d}", 9, MUTED, True, PP_ALIGN.RIGHT, margin=0)


def app_window(slide, x, y, w, h, view, subtitle, content, accent=YELLOW):
    """Editable product-interface preview in TripSync's actual UI palette."""
    shape(slide, x, y, w, h, SURFACE, INK)
    top = max(.36, h * .10)
    shape(slide, x, y, w, top, CORAL, INK, rounded=True)
    text(slide, x+.18, y+.04, w*.42, top-.08, "◉  TripSync", max(9, int(top*22)), INK, True, margin=0)
    text(slide, x+w*.60, y+.04, w*.34, top-.08, "Overview   Trips   Documents", max(6.5, top*13), INK, True, PP_ALIGN.RIGHT, margin=0)
    # Cream navigation rail and main panel echo the live web workspace.
    rail = min(.48, w*.13)
    shape(slide, x+.02, y+top, rail, h-top-.02, PAPER, PAPER, rounded=False)
    for i, c in enumerate((YELLOW, MINT, BLUE, CORAL, RED)):
        cy = y+top+.20+i*max(.29,(h-top-.3)/7)
        shape(slide, x+.12, cy, .20, .20, c, INK, rounded=True, kind=MSO_SHAPE.OVAL)
    mx=x+rail+.18; mw=w-rail-.36
    text(slide,mx,y+top+.08,mw,.34,view,max(10,int(h*3.8)),INK,True,margin=0)
    text(slide,mx,y+top+.43,mw,.28,subtitle,max(7.5,int(h*2.1)),MUTED,margin=0)
    content(slide,mx,y+top+.82,mw,h-top-1.0,accent)


def draw_dashboard(slide,x,y,w,h,accent):
    gap=.12; cw=(w-gap)/2; ch=(h-.17)/2
    for i,(label,num,col) in enumerate([("Active trip plans","1",MINT),("Travel groups","1",BLUE),("People interested","2",CORAL),("Unread updates","0",YELLOW)]):
        xx=x+(i%2)*(cw+gap); yy=y+(i//2)*(ch+.12)
        shape(slide,xx,yy,cw,ch,SURFACE,INK)
        shape(slide,xx+.08,yy+.09,.22,.22,col,INK,rounded=True,kind=MSO_SHAPE.OVAL)
        text(slide,xx+.38,yy+.07,cw-.44,.24,label,8,MUTED,margin=0)
        text(slide,xx+.38,yy+.30,cw-.44,.36,num,max(14,int(ch*15)),INK,True,margin=0)


def draw_itinerary(slide,x,y,w,h,accent):
    for i,(time,title,place) in enumerate([("DAY 1 · 14:00","Arrive and settle in","Munnar town"),("DAY 2 · 06:30","Sunrise drive","Confirm local road conditions"),("DAY 2 · 11:00","Tea garden walk","Add a group suggestion")]):
        yy=y+i*h/3
        if i: rule(slide,x,yy,x+w,yy,LINE,.6)
        pill(slide,x,yy+.05,.92,time,accent,INK,7)
        text(slide,x+1.02,yy+.03,w-1.04,.26,title,9.5,INK,True,margin=0)
        text(slide,x+1.02,yy+.30,w-1.04,.23,place,7.5,MUTED,margin=0)


def draw_split(slide,x,y,w,h,accent):
    gap=.09; cw=(w-gap*2)/3
    for i,(label,cost,col) in enumerate([("PLACE A","₹1,200",MINT),("PLACE B","₹1,800",BLUE),("VISIT BOTH","₹2,700",YELLOW)]):
        xx=x+i*(cw+gap)
        shape(slide,xx,y,cw,h*.70,SURFACE,INK)
        text(slide,xx+.04,y+.10,cw-.08,.25,label,8,INK,True,PP_ALIGN.CENTER,margin=0)
        text(slide,xx+.04,y+.43,cw-.08,.35,cost,12,INK,True,PP_ALIGN.CENTER,margin=0)
        pill(slide,xx+.10,y+h*.79,cw-.20,"WITHIN BUDGET",col,INK,6.5)


def draw_expenses(slide,x,y,w,h,accent):
    for i,(label,amount,col) in enumerate([("Shared cab deposit","₹2,400",CORAL),("Dinner · EUR","€64",BLUE),("Group balance","₹1,150",MINT)]):
        yy=y+i*h/3
        if i: rule(slide,x,yy,x+w,yy,LINE,.6)
        shape(slide,x+.02,yy+.12,.24,.24,col,INK,rounded=True,kind=MSO_SHAPE.OVAL)
        text(slide,x+.36,yy+.07,w*.57,.29,label,8.5,INK,True,margin=0)
        text(slide,x+w*.68,yy+.07,w*.31,.29,amount,9.3,INK,True,PP_ALIGN.RIGHT,margin=0)


def draw_vault(slide,x,y,w,h,accent):
    shape(slide,x,y,w,h*.58,PAPER,LINE)
    text(slide,x+.15,y+.07,w-.3,.26,"PRIVATE & TRIP DOCUMENTS",8,RED,True,margin=0)
    for i,name in enumerate(("Travel insurance.pdf","Stay confirmation.pdf")):
        yy=y+.40+i*.38
        shape(slide,x+.11,yy,.25,.28,WHITE,LINE,rounded=True)
        text(slide,x+.43,yy,w*.59,.27,name,7.8,INK,True,margin=0)
        pill(slide,x+w-.82,yy+.01,.70,"ENCRYPTED",MINT,INK,6)
    pill(slide,x+.13,y+h*.68,w*.42,"SAVE OFFLINE",YELLOW,INK,7)
    pill(slide,x+w*.59,y+h*.68,w*.30,"DEVICE ONLY",BLUE,INK,6.5)


def draw_ai(slide,x,y,w,h,accent):
    steps=[("1","Understand",MINT),("2","Discover",BLUE),("3","Score",YELLOW),("4","Plan",CORAL),("5","Verify",RED)]
    gap=.08; cw=(w-gap*4)/5
    for i,(n,title,col) in enumerate(steps):
        xx=x+i*(cw+gap)
        shape(slide,xx,y,cw,h*.56,SURFACE,INK)
        shape(slide,xx+cw*.36,y+.08,cw*.28,cw*.28,col,INK,rounded=True,kind=MSO_SHAPE.OVAL)
        text(slide,xx+cw*.36,y+.09,cw*.28,cw*.25,n,8,INK,True,PP_ALIGN.CENTER,margin=0)
        text(slide,xx+.02,y+.43,cw-.04,.28,title,7.5,INK,True,PP_ALIGN.CENTER,margin=0)
        if i<4: text(slide,xx+cw,y+.18,gap,.2,"›",12,RED,True,PP_ALIGN.CENTER,margin=0)
    shape(slide,x,y+h*.68,w,h*.30,MINT,INK)
    text(slide,x+.1,y+h*.70,w-.2,h*.26,"Grounded places · group fit · a day-by-day plan",8,INK,True,PP_ALIGN.CENTER,margin=0)


def content_slide(prs,n,section,title,subtitle,draw,notes_text):
    s=prs.slides.add_slide(prs.slide_layouts[6]); header(s,n,section,title,subtitle); draw(s); note(s,notes_text); return s


def build():
    prs=Presentation(); prs.slide_width=inch(SW); prs.slide_height=inch(SH)
    prs.core_properties.title="TripSync | Product, AI and Enterprise Architecture"
    prs.core_properties.subject="Project 09 group travel planning solution, features and implementation methods"
    prs.core_properties.author="TripSync"
    blank=prs.slide_layouts[6]

    # 1 — Cover uses the actual product destination artwork.
    s=prs.slides.add_slide(blank); bg(s,CORAL)
    shape(s,0,0,.18,SH,RED,RED,False)
    text(s,.78,.65,4.3,.38,"TRIPSYNC",14,INK,True,margin=0)
    text(s,.78,1.48,5.4,1.58,"Group travel,\nfinally in sync.",34,INK,True,valign=MSO_ANCHOR.TOP,margin=0)
    text(s,.80,3.35,4.9,.78,"One shared workspace for the itinerary, group decisions, expenses and travel documents.",17,MUTED,valign=MSO_ANCHOR.TOP,margin=0)
    pill(s,.82,4.55,2.70,"AGENTIC AI & SKILLS HACKATHON",YELLOW,INK,8)
    text(s,.82,6.75,5.3,.25,"PROJECT BRIEF 09  |  PRODUCT + ARCHITECTURE",9,INK,True,margin=0)
    if HERO.exists():
        with Image.open(HERO) as image:
            image=image.convert("RGB")
            side=min(image.width,image.height)
            left=(image.width-side)//2; top=(image.height-side)//2
            image.crop((left,top,left+side,top+side)).save(HERO_PNG,"PNG")
        # Fine dark frame echoes the defined edge used in the live UI.
        shape(s,6.2,.55,6.4,6.35,WHITE,INK,True)
        s.shapes.add_picture(str(HERO_PNG),inch(6.28),inch(.63),width=inch(6.24),height=inch(6.19))
    note(s,"Introduce TripSync as the response to Project Brief 09. The deck follows the product workflows, then explains the implementation architecture and the technologies or methods used for each of the ten technical areas. The cover image is the project’s own Munnar artwork.")

    # 2 — narrative map
    def agenda(slide):
        columns=[("01","The problem","What breaks when trip planning lives across chats, email and spreadsheets",RED),("02","The product","A shared plan, conflict decisions, expense records and document vault",MINT), ("03","The system","Agents, API, storage, security, observability and enterprise methods",BLUE)]
        for i,(num,title,body,col) in enumerate(columns):
            x=.74+i*4.10
            shape(slide,x,2.35,3.76,2.75,SURFACE,INK)
            pill(slide,x+.22,2.58,.55,num,col,INK,9)
            text(slide,x+.22,3.22,3.22,.46,title,19,INK,True,margin=0)
            text(slide,x+.22,3.86,3.20,.88,body,12,MUTED,valign=MSO_ANCHOR.TOP,margin=0)
    content_slide(prs,2,"Overview","What this project solves and how it is built","Product workflows first, then the architecture and implementation methods behind them.",agenda,"Use this slide to orient the audience: the presentation moves from the brief’s user problem to the product experience and then to the technical architecture and methods. Items identified as proposals remain future-state designs.")

    # 3 — problem
    def problem(slide):
        items=[("Booking details get scattered","Flights, stays and transport confirmations remain in separate inbox threads.",RED,"LOST CONTEXT"),("The daily plan becomes unclear","Ideas and schedule changes are split across group chat and personal notes.",YELLOW,"MISSED UPDATES"),("Shared costs create friction","People lose track of who paid and how much each traveller owes.",BLUE,"UNCLEAR BALANCES")]
        for i,(t,b,c,tag) in enumerate(items):
            x=.75+i*4.08; card(slide,x,2.25,3.73,2.45,t,b,c,title_size=15,body_size=12)
            pill(slide,x+.2,4.92,1.55,tag,c,INK,7.5)
        shape(slide,.75,5.62,11.85,.65,INK,INK)
        text(slide,1.02,5.72,11.30,.40,"The core gap: no shared, current source of truth for the whole trip.",16,WHITE,True,PP_ALIGN.CENTER,margin=0)
    content_slide(prs,3,"Problem statement","Group trips break across disconnected tools","The scenario in the participant handbook centers on shared itinerary, document and cost management.",problem,"Source: Agentic AI & Skills Hackathon Participant Handbook, Project Brief 09. The problem statement describes confirmations spread across email, disagreement about shared payments, and confusion over the daily schedule.")

    # 4 — product overview
    def solution(slide):
        mods=[("Plan together","Day-by-day ideas, reactions, polls, reminders and discussion",RED,"ITINERARY"),("Decide as a group","Compare places A, B and both against cost and time limits",BLUE,"SPLIT PLANNER"),("Keep trip records","Expense allocations, balances, private or shared documents",MINT,"EXPENSES + VAULT")]
        for i,(t,b,c,tag) in enumerate(mods):
            x=.75+i*4.08; card(slide,x,2.20,3.73,2.45,t,b,c,title_size=16,body_size=12)
            pill(slide,x+.20,4.91,1.7,tag,c,INK,7.5)
        rule(slide,1.8,5.75,11.55,5.75,RED,2)
        for x,c in [(1.8,RED),(6.68,BLUE),(11.55,MINT)]: shape(slide,x-.09,5.66,.18,.18,c,INK,True,MSO_SHAPE.OVAL)
    content_slide(prs,4,"Solution","TripSync brings planning, choices and records into one workspace","Group members can contribute ideas, respond to plans and see the shared trip context.",solution,"The product combines the three workflows in the brief: a collaborative itinerary, a shared ticket and document folder with offline access, and a multi-currency expense splitter. Additional project functions include trip groups, destination discovery, partner stays, discussion and notifications.")

    # 5 — feature map with UI previews
    def dashboard(slide):
        app_window(slide,.78,2.12,7.15,4.24,"Overview","Active plans, group activity and the next shared trip",draw_dashboard,YELLOW)
        card(slide,8.35,2.33,4.15,1.05,"Trip pulse","See interested members and the current plan status.",MINT,title_size=13,body_size=10.5)
        card(slide,8.35,3.63,4.15,1.05,"Recent itinerary","Keep the next activities visible from the overview.",BLUE,title_size=13,body_size=10.5)
        card(slide,8.35,4.93,4.15,1.05,"One-click navigation","Open trips, groups, documents, notifications and settings.",RED,title_size=13,body_size=10.5)
        text(slide,.82,6.51,11.8,.22,"Interface view is an editable visual representation of the product UI.",8.5,MUTED,italic=True,margin=0)
    content_slide(prs,5,"Product tour","The overview gives travellers a quick read on the trip","It surfaces active plans, group activity, upcoming itinerary items and direct navigation.",dashboard,"This is an illustrative, editable representation of the app’s overview screen. The live interface has the same warm coral header, cream navigation rail, ink text and bright status accents. The screen summarizes the seeded trip workspace without placing login information in the sign-in view.")

    # 6 — collaborative trip
    def itinerary(slide):
        app_window(slide,.76,2.10,7.45,4.28,"Shared itinerary","Suggest ideas, keep a day sequence and react together",draw_itinerary,MINT)
        card(slide,8.63,2.22,3.85,1.07,"Suggestions and votes","Members can add an activity and react to ideas.",RED,title_size=13,body_size=10)
        card(slide,8.63,3.54,3.85,1.07,"Reminders","Trip activities can trigger in-app reminder notifications.",BLUE,title_size=13,body_size=10)
        card(slide,8.63,4.86,3.85,1.07,"Polls and discussion","Capture a group choice or a trip-specific note in context.",YELLOW,title_size=13,body_size=10)
        text(slide,.82,6.52,11.8,.20,"Confirm operating hours, routes and weather with providers; they are not guaranteed by the plan.",8.5,MUTED,italic=True,margin=0)
    content_slide(prs,6,"Itinerary","The shared itinerary makes changes visible to the group","Ideas, votes, discussion and reminders stay tied to a trip and its members.",itinerary,"The browser workspace supports multi-day itinerary items, likes, reminders, polls, discussion comments and trip lifecycle controls. Reminder workers create in-app notifications; opt-in push requires a configured Expo project and a native build. The app advises users to confirm operating hours, routes and weather with providers.")

    # 7 — split decision
    def split(slide):
        app_window(slide,.75,2.10,7.40,4.30,"Resolve a split","Compare place A, place B and a plan to visit both",draw_split,YELLOW)
        steps=[("1","Enter estimates","Costs and travel times from the group"),("2","Check constraints","Per-person budget and available time"),("3","Compare options","A, B or both if feasible"),("4","Open a poll","Let the travellers choose")]
        for i,(n,t,b) in enumerate(steps):
            yy=2.18+i*.98; shape(slide,8.55,yy,.39,.39,(RED,BLUE,MINT,YELLOW)[i],INK,True,MSO_SHAPE.OVAL)
            text(slide,8.55,yy+.01,.39,.35,n,10,INK,True,PP_ALIGN.CENTER,margin=0)
            text(slide,9.05,yy,3.35,.30,t,12,INK,True,margin=0)
            text(slide,9.05,yy+.34,3.30,.43,b,9.5,MUTED,valign=MSO_ANCHOR.TOP,margin=0)
        text(slide,.82,6.54,11.9,.20,"Uses user-entered estimates; it does not provide live routing, ticket prices or bookings.",8.5,MUTED,italic=True,margin=0)
    content_slide(prs,7,"Group decisions","A split choice can be resolved with a budget-aware compromise","When both places fit the budget and time, offer both; otherwise surface feasible alternatives for a vote.",split,"The split planner addresses a common stalemate: half the group prefers a nearby place while the rest prefers another. It compares A, B and both using the group's manually entered costs and travel times, budget and time window. Feasible options can be turned into a poll. It does not use live maps or provider quotes.")

    # 8 — expenses
    def expenses(slide):
        app_window(slide,.76,2.10,7.1,4.30,"Shared costs","Record a receipt and make the balances understandable",draw_expenses,BLUE)
        blocks=[("Supported currencies","INR, USD, EUR and GBP receipts",CORAL),("Split logic","Equal or custom participant allocations",YELLOW),("Rate snapshot","Store the INR conversion and its source",MINT),("Settle-up","Suggested transfers; payments stay outside TripSync",BLUE)]
        for i,(t,b,c) in enumerate(blocks):
            x=8.20+(i%2)*2.20; y=2.32+(i//2)*1.62
            card(slide,x,y,2.05,1.32,t,b,c,title_size=11.5,body_size=8.5)
        text(slide,.82,6.52,11.9,.20,"Exchange rates can differ from a bank or card rate; confirm the amount before settling.",8.5,MUTED,italic=True,margin=0)
    content_slide(prs,8,"Expenses","Expense records show who paid and how the group can settle","Local currency receipts preserve amounts, while balances use saved INR conversions.",expenses,"Expenses support INR, USD, EUR and GBP, equal or custom allocations, dated reference FX quotes or manual rates, and stored INR snapshots. Integer minor units keep allocations consistent. Suggested settlements are greedy netting proposals, not guaranteed globally minimal, and TripSync does not move money.")

    # 9 — vault
    def vault(slide):
        app_window(slide,.76,2.10,7.1,4.30,"Document vault","Keep trip files private or share with authorized participants",draw_vault,MINT)
        card(slide,8.18,2.19,4.25,1.03,"Access follows trip membership","Private files remain owner-only; shared files are guarded by trip access rules.",RED,title_size=12,body_size=9.5)
        card(slide,8.18,3.47,4.25,1.03,"Encrypted server copy","Fernet encryption protects the stored document payload.",BLUE,title_size=12,body_size=9.5)
        card(slide,8.18,4.75,4.25,1.03,"Per-device offline copy","AES-GCM with a passphrase-derived key; TripSync cannot recover the passphrase.",YELLOW,title_size=12,body_size=9.5)
        text(slide,.82,6.52,11.9,.20,"Use synthetic files in demos; exported copies cannot be remotely recalled.",8.5,MUTED,italic=True,margin=0)
    content_slide(prs,9,"Documents","The vault separates sharing permissions from device-level offline copies","Travellers explicitly save an encrypted offline copy and choose its passphrase on each device.",vault,"The API applies owner and trip-member checks for listing and downloading files. Server copies are encrypted with Fernet. Browser offline copies use IndexedDB with AES-GCM and PBKDF2-derived keys; native copies use the Expo sandbox. Passphrases are not stored or recoverable. Deleting a device copy does not delete a server copy. Production needs stable, backed-up keys, malware scanning and private object storage.")

    # 10 — ai agent flow
    def agents(slide):
        app_window(slide,.75,2.08,7.55,4.33,"Plan with AI","A natural-language request becomes grounded trip options",draw_ai,BLUE)
        cards=[("Intent parser","Destination, budget, group, dates and interests",MINT),("Place discovery","Catalogue, curated place knowledge, optional POI import",BLUE),("Group-fit scoring","Interests, season, budget and group size",YELLOW),("Itinerary planner","Sequence only discovered place IDs",CORAL),("Grounded critic","Reject unknown IDs and add useful caveats",RED)]
        for i,(t,b,c) in enumerate(cards):
            yy=2.10+i*.82; pill(slide,8.55,yy,.36,str(i+1),c,INK,8)
            text(slide,9.02,yy,3.18,.27,t,11.5,INK,True,margin=0)
            text(slide,9.02,yy+.30,3.3,.39,b,8.4,MUTED,valign=MSO_ANCHOR.TOP,margin=0)
        text(slide,.82,6.52,11.9,.20,"Interface view illustrates the five-agent flow; place hours, availability and prices are not guaranteed.",8.5,MUTED,italic=True,margin=0)
    content_slide(prs,10,"AI concierge","Five specialist agents convert a travel request into an explainable shortlist","The configured LLM can help plan and explain; the catalogue and backend validate the places.",agents,"The five implemented agents are IntentParserAgent, PlaceDiscoveryAgent, GroupFitScoringAgent, ItineraryPlannerAgent and GroundedCriticAgent. Every model-referenced place ID is checked against discovered candidates. Results are persisted in the NoSQL agent_runs collection and emit an outbox event. Optional compatible LLMs or Gemini can explain supplied facts; without an available model, local sequencing and ranking remain usable.")

    # 11 — recommendation methods
    def recommend(slide):
        dims=[("Interest fit","Match tags to the group’s stated interests",MINT),("Season fit","Apply seasonal context and caveats",BLUE),("Budget fit","Compare cost bands with the stated limit",YELLOW),("Group fit","Check capacity and group constraints",CORAL)]
        for i,(t,b,c) in enumerate(dims):
            x=.78+(i%2)*4.28; y=2.18+(i//2)*1.55
            card(slide,x,y,3.95,1.18,t,b,c,title_size=13,body_size=10)
        shape(slide,9.48,2.25,2.78,2.95,INK,INK)
        text(slide,9.72,2.52,2.3,.40,"0–99",25,YELLOW,True,PP_ALIGN.CENTER,margin=0)
        text(slide,9.72,3.08,2.3,.58,"Match score with visible component reasons",11,WHITE,True,PP_ALIGN.CENTER,margin=0)
        text(slide,9.72,3.95,2.3,.86,"Place IDs validated\nSource freshness caveat\nProvider details not invented",9.5,RGBColor(255,241,219),align=PP_ALIGN.CENTER,margin=0)
        shape(slide,.82,5.52,8.28,.72,MINT,INK)
        text(slide,1.03,5.64,7.88,.44,"A recommendation should say why it fits and what still needs confirmation.",13,INK,True,PP_ALIGN.CENTER,margin=0)
    content_slide(prs,11,"Recommendation methods","Recommendations combine four transparent fit signals","Catalogued candidates, scoring dimensions and a constrained planning step keep suggestions explainable.",recommend,"Group fit score is derived from interest, season, budget and group fit. The backend does not treat an LLM as a source of truth: it filters candidate IDs, validates the plan against the known set, and includes freshness and provider caveats. It cannot guarantee current business hours, availability, route conditions or final prices.")

    # 12 — architecture
    def architecture(slide):
        # Client tier
        card(slide,.72,2.10,5.74,.88,"Web client","Browser SPA + MFE host and feature remotes",RED, title_size=13,body_size=9.5)
        card(slide,6.86,2.10,5.74,.88,"Mobile client","Expo React Native targets web, iOS and Android",BLUE,title_size=13,body_size=9.5)
        rule(slide,3.59,2.99,3.59,3.20,RED,1.6); rule(slide,9.73,2.99,9.73,3.20,BLUE,1.6)
        shape(slide,.72,3.22,11.88,.72,INK,INK)
        text(slide,.99,3.31,3.3,.36,"FASTAPI BFF",14,WHITE,True,margin=0)
        text(slide,4.2,3.34,8.0,.3,"REST /api/v1  ·  GraphQL /graphql  ·  auth  ·  policies",11,RGBColor(255,241,219),True,PP_ALIGN.RIGHT,margin=0)
        services=[("Trip domains","Groups · itinerary · expenses · vault",MINT),("AI agents","Discover · score · plan · verify",YELLOW),("Operations","Cache · events · metrics · alerts",CORAL)]
        for i,(t,b,c) in enumerate(services):
            x=.72+i*4.08; card(slide,x,4.34,3.73,.85,t,b,c,title_size=12,body_size=9)
            rule(slide,x+1.86,3.95,x+1.86,4.30,LINE,1.2)
        stores=[("SQL","Trips + separate auth DB",RED),("NoSQL","Mongo adapter / JSON fallback",BLUE),("Cache","Redis / memory TTL",YELLOW),("Events","Outbox → local bus / Kafka",MINT)]
        for i,(t,b,c) in enumerate(stores):
            x=.72+i*3.03; card(slide,x,5.48,2.77,.88,t,b,c,title_size=11,body_size=8.2)
            rule(slide,x+1.38,5.20,x+1.38,5.44,LINE,1)
        text(slide,.77,6.56,11.7,.18,"Redis, MongoDB, Kafka and managed database adapters are optional; local fallbacks run the demo.",8.2,MUTED,italic=True,margin=0)
    content_slide(prs,12,"System architecture","Web and mobile clients share a FastAPI backend and service layer","The backend connects trip workflows, five agents, stores, cache, events and operations.",architecture,"Architecture diagram reflects the workspace. The browser app and Expo client are distinct clients. The FastAPI BFF exposes REST and GraphQL, calls domain services and the agent pipeline, then uses SQL, NoSQL, cache, outbox and observability adapters. Auth credentials have a separate SQLite file. Managed services and Kafka are optional or proposed until deployed.")

    # 13 — storage
    def storage(slide):
        rows=[("Relational data","SQLAlchemy → SQLite / PostgreSQL","Trips, groups, expenses, sessions and outbox"),("Credentials","Separate auth.sqlite3","Email and password hashes, independent file"),("Document collections","MongoDB adapter / local JSON","Agent runs, curated knowledge and CDC archive"),("Cache","Redis adapter / in-memory TTL","Cache-aside reads, versioned namespaces, invalidation"),("Device vault","Browser IndexedDB / Expo sandbox","Explicitly saved AES-GCM encrypted copies")]
        headers=[("STORE",.80,2.05),("TECHNOLOGY",3.05,3.45),("ROLE",6.75,5.45)]
        for name,x,w in headers: text(slide,x,2.12,w,.28,name,9,RED,True,margin=0)
        rule(slide,.80,2.48,12.4,2.48,INK,1.2)
        for i,(a,b,c) in enumerate(rows):
            y=2.61+i*.72
            if i%2==0: shape(slide,.78,y-.05,11.6,.63,SURFACE,SURFACE)
            text(slide,.90,y,1.9,.40,a,10.5,INK,True,margin=0)
            text(slide,3.05,y,3.35,.40,b,9.7,INK,True,margin=0)
            text(slide,6.75,y,5.35,.42,c,9.3,MUTED,margin=0)
        text(slide,.82,6.35,11.8,.24,"Polyglot storage separates transactional records, flexible documents, low-latency cache and per-device secrets.",9,MUTED,italic=True,margin=0)
    content_slide(prs,13,"Data architecture","Each store has a specific job in the trip workflow","SQL, document collections, cache and device storage are separated by access pattern.",storage,"Credentials are stored in the physically separate auth.sqlite3 database. Trip records live in the main relational database. The NoSQL adapter supports MongoDB and a persistent local JSON fallback. Redis has a thread-safe in-memory LRU/TTL fallback. Offline encrypted copies exist only on the traveller’s device after explicit save.")

    # 14 — APIs + events
    def api(slide):
        layers=[("Client request","SPA / Expo sends JSON or GraphQL query",RED),("FastAPI BFF","Authentication, validation, role and trip membership policies",BLUE),("Domain write","Database transaction stores business change + outbox event",MINT),("Delivery and cache","SSE / WebSocket update; cache invalidation refreshes views",YELLOW)]
        for i,(t,b,c) in enumerate(layers):
            y=2.10+i*.96; shape(slide,.92,y,.44,.44,c,INK,True,MSO_SHAPE.OVAL)
            text(slide,.92,y+.02,.44,.36,str(i+1),10,INK,True,PP_ALIGN.CENTER,margin=0)
            text(slide,1.55,y,2.45,.32,t,12,INK,True,margin=0)
            text(slide,4.18,y,7.9,.46,b,10,MUTED,margin=0)
            if i<3: rule(slide,1.14,y+.46,1.14,y+.87,INK,1.2)
        shape(slide,.92,6.02,11.10,.45,INK,INK)
        text(slide,1.10,6.09,10.72,.28,"REST + OpenAPI  |  GraphQL  |  transactional outbox  |  SSE + WebSocket  |  optional Kafka",10,WHITE,True,PP_ALIGN.CENTER,margin=0)
    content_slide(prs,14,"APIs and events","Trip changes flow through validated APIs and a transactional outbox","Outbox events keep local updates reliable; distributed streaming is an optional adapter.",api,"FastAPI serves `/api/v1/*` REST with OpenAPI documentation and `/graphql` queries. Database changes and outbox event rows are written in the same transaction. Local event delivery supports server-sent events and WebSocket. Kafka is an optional producer integration and not represented as deployed in the local workspace.")

    # 15 — security
    def security(slide):
        groups=[("Identity","Separate credential DB\nArgon2id / PBKDF2 fallback\nSigned, expiring sessions",RED),("Authorization","Trip membership checks\nOwner-only private files\nRole-protected operations",BLUE),("File protection","Fernet server encryption\nAES-GCM offline encryption\nSize, MIME and signature checks",MINT),("Operations","Security scans in CI\nOptional ClamAV and private S3\nStable key rotation and backups",YELLOW)]
        for i,(t,b,c) in enumerate(groups):
            x=.75+(i%2)*6.1; y=2.18+(i//2)*1.83
            card(slide,x,y,5.72,1.48,t,b,c,title_size=14,body_size=10)
        shape(slide,.77,6.02,11.8,.45,INK,INK)
        text(slide,1.0,6.09,11.35,.28,"Production deployment requires managed keys, a working scanner and private object storage.",10,WHITE,True,PP_ALIGN.CENTER,margin=0)
    content_slide(prs,15,"Security and privacy","Access controls and encryption protect trip and document data","Credential isolation, membership checks, upload validation and encrypted device copies form the core controls.",security,"Passwords are stored only as hashes in auth.sqlite3; the app uses signed expiring sessions, throttling and role checks. Trip-linked files require access as an organizer or accepted/interested/maybe participant. Document uploads check size, MIME and signature. Fernet protects stored content. Offline AES-GCM keys are derived from passphrases that the app does not save. Production scanner, S3, recovery and key-management paths require live deployment validation.")

    # 16 — observability
    def ops(slide):
        channels=[("Logs","Structured JSON logs",RED),("Traces","OpenTelemetry hooks",BLUE),("Metrics","Prometheus /metrics · p50/p95",MINT),("Alerts","Alert evaluator + Grafana dashboard",YELLOW)]
        for i,(t,b,c) in enumerate(channels):
            x=.82+i*3.10; shape(slide,x,2.32,2.73,1.38,SURFACE,INK)
            shape(slide,x+.16,2.53,.34,.34,c,INK,True,MSO_SHAPE.OVAL)
            text(slide,x+.61,2.48,1.9,.35,t,14,INK,True,margin=0)
            text(slide,x+.18,3.03,2.35,.42,b,9.7,MUTED,align=PP_ALIGN.CENTER,margin=0)
        rule(slide,1.55,4.45,11.77,4.45,RED,2)
        for x in (1.55,4.65,7.75,10.85): shape(slide,x-.07,4.38,.14,.14,RED,INK,True,MSO_SHAPE.OVAL)
        text(slide,1.12,4.77,11.05,.47,"Request → agent run → database and event stream → dashboard and alert",13,INK,True,PP_ALIGN.CENTER,margin=0)
        card(slide,1.03,5.53,5.2,.68,"Visible in the workspace","System & MFE surfaces cache, registry, events and alert state.",BLUE,title_size=11,body_size=8.5)
        card(slide,7.03,5.53,5.2,.68,"Security review","Ruff, Bandit, pip-audit, Semgrep, Trivy and Dependabot artifacts.",MINT,title_size=11,body_size=8.5)
    content_slide(prs,16,"Operations","Logs, traces, metrics and alerts make system behavior visible","Observability tools connect requests and agent runs to operational signals.",ops,"The project includes structured JSON logs, OpenTelemetry hooks, p50/p95 request latency, Prometheus metrics and an alert evaluator. The System & MFE page exposes operations data. CI includes Ruff, Bandit, pip-audit, Semgrep, Trivy and TypeScript checks; Dependabot is configured. Production telemetry pipelines require deployment and operational ownership.")

    # 17 — ten evaluation factors represented as implementation methods
    def ten_areas(slide):
        data=[("01","Cross-platform","Web SPA + Expo React Native","Implemented clients; native parity still needs device validation",RED),
              ("02","MFE + BFF","Manifest, loader, event bus + FastAPI","Modular web remotes share one backend",BLUE),
              ("03","API design","REST / OpenAPI + GraphQL","Both protocols are exposed by the BFF",MINT),
              ("04","Caching","Redis adapter + LRU/TTL fallback","Cache-aside, namespaces and invalidation",YELLOW),
              ("05","Polyglot data","SQLAlchemy + Mongo adapter / JSON","Relational trip state and document collections",CORAL),
              ("06","Events / CDC","Transactional outbox + SSE / WebSocket","Kafka producer is optional, not locally deployed",RED),
              ("07","Code / security","CI scanners + dependency review","Ruff, Bandit, pip-audit, Semgrep, Trivy",BLUE),
              ("08","Observability","JSON logs + OTel + Prometheus","Latency, alerts and dashboard surfaces",MINT),
              ("09","Scale strategy","Docker + stateless BFF + workers","HPA, regions and managed HA are proposed",YELLOW),
              ("10","Legacy method","ACL + mTLS + idempotency + breaker","Adapter is simulated; no live legacy service",CORAL)]
        for i,(num,title,method,status,col) in enumerate(data):
            row=i//2; c=i%2; x=.76+c*6.10; y=2.00+row*.88
            shape(slide,x,y,5.82,.72,SURFACE,LINE)
            pill(slide,x+.12,y+.17,.42,num,col,INK,7.5)
            text(slide,x+.68,y+.08,1.55,.26,title,10.2,INK,True,margin=0)
            text(slide,x+2.22,y+.06,3.38,.25,method,8.3,INK,True,margin=0)
            text(slide,x+2.22,y+.34,3.42,.24,status,7.1,MUTED,margin=0)
    content_slide(prs,17,"Technical areas","The ten technical areas map to specific tools and methods","Implemented components are separated from optional integrations and future-state proposals.",ten_areas,"This slide summarizes the implementation technologies and methods associated with all ten technical areas in the participant handbook. It is not an evaluation plan. Cross-platform coverage includes separate web and Expo clients. Kafka, managed HA, autoscaling and the live legacy integration remain optional or proposed until they are deployed and verified.")

    # 18 — scale and legacy proposals
    def future(slide):
        columns=[("Deployment and scale","PROPOSED TARGET ARCHITECTURE",RED,["Containerized stateless BFF replicas behind a WAF / load balancer","Scale request pods on load and p95 latency; scale workers on queue lag","Managed SQL with tested replication, backups and failover","Regional cache and recovery procedures with defined RPO / RTO"]),("Legacy integration","PROPOSED ADAPTER METHOD",BLUE,["Keep SOAP / Java service private behind VPN or PrivateLink + mTLS","Normalize legacy records through an anti-corruption layer","Use idempotency keys, timeouts, circuit breaker and quarantine","Import validated records into authorized trip and document domains"])]
        for i,(t,tag,c,items) in enumerate(columns):
            x=.78+i*6.12; shape(slide,x,2.14,5.73,3.78,SURFACE,INK)
            pill(slide,x+.22,2.37,2.28,tag,c,INK,7.2)
            text(slide,x+.22,2.91,5.2,.40,t,16,INK,True,margin=0)
            for j,item in enumerate(items):
                y=3.55+j*.55; shape(slide,x+.25,y+.04,.13,.13,c,INK,True,MSO_SHAPE.OVAL)
                text(slide,x+.50,y,4.95,.46,item,9.2,MUTED,valign=MSO_ANCHOR.TOP,margin=0)
        shape(slide,.80,6.15,11.7,.42,YELLOW,INK)
        text(slide,1.0,6.20,11.3,.28,"These are design methods and deployment artifacts, not claims of live multi-region or agency integration.",9,INK,True,PP_ALIGN.CENTER,margin=0)
    content_slide(prs,18,"Enterprise methods","Scale and legacy integration are documented future-state designs","Docker artifacts and a legacy ACL simulation support the proposal; external services are not deployed locally.",future,"The workspace documents a proposed scaling strategy and includes Docker artifacts. HPA, regional failover and managed-service operations have not been demonstrated. The legacy availability endpoint simulates an ACL contract; it is not connected to an external agency or booking provider. The methods shown are design recommendations for implementation.")

    # 19 — source-aware product close
    def close(slide):
        shape(slide,.78,2.16,7.20,3.54,INK,INK)
        text(slide,1.14,2.52,6.5,.44,"A demo can show the product today",19,WHITE,True,margin=0)
        demo=["Create and open a shared trip","Compare a split choice and start a poll","Record a sample expense and review balances","Ask the AI concierge for place suggestions","Save a synthetic test file for offline use"]
        for i,line_text in enumerate(demo):
            y=3.18+i*.44; shape(slide,1.15,y+.06,.15,.15,(MINT,BLUE,YELLOW,CORAL,RED)[i],INK,True,MSO_SHAPE.OVAL)
            text(slide,1.46,y,5.9,.30,line_text,10.5,WHITE,margin=0)
        card(slide,8.42,2.28,3.97,1.17,"Current local product","Core web workflows and local fallbacks are runnable.",MINT,title_size=12.5,body_size=9.5)
        card(slide,8.42,3.78,3.97,1.17,"External services","LLM keys, maps, live bookings and managed infrastructure need configuration or deployment.",YELLOW,title_size=12.5,body_size=9.2)
        text(slide,.83,6.12,11.8,.38,"TripSync makes group trip planning easier to follow, explain and share.",16,RED,True,PP_ALIGN.CENTER,margin=0)
    content_slide(prs,19,"Close","A shared itinerary is the starting point for a better group trip","TripSync brings the plan, the trade-offs and the trip records into one place.",close,"Close by connecting the user problem to the product demonstration. Show the planner, itinerary, expenses, AI recommendations and document vault. Be candid that external providers and enterprise infrastructure need separate setup. Avoid presenting indicative catalogue information as a booking or a live quote.")

    OUT.parent.mkdir(parents=True,exist_ok=True); prs.save(OUT); return OUT


if __name__ == "__main__":
    print(build())



