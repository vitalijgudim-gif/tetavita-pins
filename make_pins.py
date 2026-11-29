"""Make 1000x1500 Pinterest pins from shop photos.

Usage: python make_pins.py            -> writes pins/*.jpg and batch.json
Each pin: headline band on top, product photo, footer with sub-line + Etsy pill.
"""
import json
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent
OUT = HERE / "pins"
OUT.mkdir(exist_ok=True)

CREAM = (246, 239, 228)
TERRA = (181, 96, 59)
GREEN = (62, 92, 74)
INK = (52, 38, 30)
FONTS = Path("C:/Windows/Fonts")
F_HEAD = str(FONTS / "georgiab.ttf")
F_BODY = str(FONTS / "segoeui.ttf")
F_BOLD = str(FONTS / "segoeuib.ttf")

W, H = 1000, 1500
HEAD_H, FOOT_H = 300, 200
PHOTO_H = H - HEAD_H - FOOT_H  # 1000

ETSY = "https://www.etsy.com/listing/{}"

# file, listing id, board, kicker, headline, footer line, pin title, description
PINS = [
    dict(src="cards/mock-main.jpg", listing=4619719883, board="Custom Christmas Cards",
         kicker="PERSONALIZED CHRISTMAS CARDS", head="Your Family Photo on Christmas Cards",
         foot="Pack of 10 · Your own text inside",
         title="Custom Photo Christmas Cards with Your Family Photo – Pack of 10",
         desc="Send this year's Christmas greetings with your own family photo. Personalized folded 5x7 holiday cards, pack of 10 with envelopes, your names and message printed inside. Easy order: upload your photo and text. Perfect for family Christmas card ideas, holiday photo cards and festive greetings."),
    dict(src="05_Etsy_Photos/coloring_book/src/family_spread.jpg", listing=4620382703, board="Personalized Photo Gifts",
         kicker="PERSONALIZED GIFT", head="Your Family Photos as a Coloring Book",
         foot="10 of your own moments, drawn as coloring pages",
         title="Personalized Coloring Book from Your Family Photos – Unique Christmas Gift",
         desc="We turn your favorite family photos into hand-drawn coloring pages – a one-of-a-kind book with your family's name on the cover. A cozy Christmas activity for kids, parents and grandparents, and a meaningful personalized gift idea for the whole family."),
    dict(src="05_Etsy_Photos/coloring_book/src/grandma_girl_coloring.jpg", listing=4620382703, board="Christmas Gift Ideas",
         kicker="GIFT IDEA FOR GRANDMA", head="Color Your Own Memories Together",
         foot="Custom coloring book made from your photos",
         title="Custom Coloring Book from Photos – Christmas Gift for Grandma and Grandkids",
         desc="A Christmas gift grandma will treasure: a coloring book made from your own family photos. Color your memories together by the tree. Personalized family coloring pages, a thoughtful gift for grandparents, kids and families."),
    dict(src="05_Etsy_Photos/metal_print/out/01_hero_your_photo.jpg", listing=4620957314, board="Wall Art & Metal Prints",
         kicker="CUSTOM WALL ART", head="Your Photo on Brushed Metal",
         foot="Made to order from the photo you send",
         title="Custom Photo Print on Brushed Aluminum – Personalized Metal Wall Art",
         desc="Turn your favorite family photo into modern metal wall art. Printed on brushed aluminum, ready to hang, in several sizes. A personalized Christmas gift for mom, an anniversary gift or a stylish photo display for your home decor."),
    dict(src="05_Etsy_Photos/metal_print/out/02_how_it_works.jpg", listing=4620957314, board="Personalized Photo Gifts",
         kicker="HOW IT WORKS", head="From Your Photo to Metal Wall Art",
         foot="Choose size · Upload photo · We print & ship",
         title="Personalized Metal Photo Print – From Your Photo to Wall Art in 3 Steps",
         desc="Choose the size, upload your photo, and we print it on brushed aluminum for you. A modern personalized photo gift for parents, couples and families – great for Christmas, anniversaries and housewarming."),
    dict(src="05_Etsy_Photos/rock_santa_tee_v2/01_hero_rock_santa.jpg", listing=4615547527, board="Christmas Gift Ideas",
         kicker="FUNNY CHRISTMAS TEE", head="Rock 'n' Roll Santa Shirt",
         foot="Gift for musicians · 9 colors · S–5XL",
         title="Rock N Roll Santa Shirt – Funny Christmas Guitar Tee, Gift for Musician",
         desc="Santa shredding a Christmas tree guitar! A funny holiday t-shirt for guitar players, rock fans and anyone who loves an ugly-sweater-party alternative. Unisex, 9 colors, sizes S–5XL. A fun Christmas gift for him, for her or for the musician in your family."),
    dict(src="05_Etsy_Photos/rock_santa_tee_v2/05_model_garnet.jpg", listing=4615547527, board="Christmas Gift Ideas",
         kicker="CHRISTMAS GIFT FOR HIM", head="Sleigh the Stage This Christmas",
         foot="Rock 'n' Roll Santa tee · unisex",
         title="Funny Christmas T-Shirt for Men – Rock Santa Guitar Tee, Holiday Party Outfit",
         desc="Holiday party outfit idea: a rock 'n' roll Santa playing a Christmas tree guitar. Funny Christmas shirt for men and women, perfect gift for musicians, dads, brothers and rock music lovers."),
    dict(src="санта крейзи/ad_01_hero_all_designs.jpg", listing=4615510325, board="Christmas Gift Ideas",
         kicker="FUNNY CHRISTMAS HOODIE", head="Santa Breaks Through!",
         foot="6 designs · organic cotton · unisex",
         title="Funny Santa Hoodie – Ripped 3D Christmas Sweatshirt, Gift for Him",
         desc="Santa bursting out of your hoodie! Funny 3D ripped-effect Christmas sweatshirt in organic cotton, 6 designs and 3 colors. A unique alternative to the ugly Christmas sweater and a great Christmas gift for him, for her or for teens."),
    dict(src="05_Etsy_Photos/beanie/out/01_hero_custom_text.jpg", listing=4620995380, board="Cozy Winter Beanies",
         kicker="CUSTOM EMBROIDERED BEANIE", head="Your Name or Text, Embroidered",
         foot="3 beanie colors × 6 thread colors",
         title="Custom Embroidered Beanie with Name – Personalized Winter Hat, Christmas Gift",
         desc="A cozy ribbed cuffed beanie embroidered with any name, nickname or short phrase. Choose from 3 beanie colors and 6 thread colors. Personalized winter hat for men, women and teens – a perfect stocking stuffer and Christmas gift."),
    dict(src="05_Etsy_Photos/beanie/out/02_all_colors.jpg", listing=4620995380, board="Cozy Winter Beanies",
         kicker="PICK YOUR COLORS", head="18 Ways to Make It Yours",
         foot="Personalized ribbed beanie · made to order",
         title="Personalized Beanie Color Options – Custom Name Embroidered Winter Hat",
         desc="Mustard, charcoal grey or burgundy beanie with maroon, green, white, grey, navy or gold embroidery – 18 combinations for your custom text. Personalized winter beanie, matching family hats and cozy Christmas gift ideas."),
    dict(src="мерч чашки/Gemini_Generated_Image_72vhvs72vhvs72vh.jpg", listing=4612794146, board="Christmas Gift Ideas", cover=0.45,
         kicker="MAGIC COLOR CHANGING MUG", head="Pour Hot Tea, Watch Your Message Appear",
         foot="Personalized heat reveal mug · 11 oz",
         title="Personalized Magic Christmas Mug – Color Changing Mug with Custom Text",
         desc="Pour in hot tea or cocoa and watch your secret Christmas message appear! Personalized heat reveal color changing mug, 11 oz ceramic. A magical Christmas gift for grandma, mom, kids or a fun way to announce big news."),
    dict(src="чехол тел/case-models.jpg", listing=4612819148, board="Personalized Photo Gifts",
         kicker="CUSTOM PHOTO PHONE CASE", head="Your Favorite Photo on Your iPhone",
         foot="27 models · iPhone X to 16 Pro Max",
         title="Custom Photo Phone Case for iPhone 16, 15, 14 – Personalized Picture Tough Case",
         desc="Put your favorite photo of family, partner or pet on a protective tough phone case. Available for 27 iPhone models from iPhone X to iPhone 16 Pro Max. A personalized gift for her, for him or for yourself."),
    dict(src="мишки граффити/01_all_bears_order_names.jpg", listing=4613377512, board="Christmas Gift Ideas",
         kicker="STREETWEAR HOODIE", head="Choose Your Graffiti Bear",
         foot="7 designs · front + back print · S–3XL",
         title="Graffiti Teddy Bear Hoodie – Urban Streetwear Sweatshirt, Gift for Him or Her",
         desc="Bold graffiti teddy bear hoodies in 7 designs with front and back print. Urban hip hop streetwear in 8 colors, unisex sizes S–3XL. A cool Christmas gift for teens, him or her."),
    dict(src="calendar_eu_promo/05_gift.jpg", listing=4611879729, board="Christmas Gift Ideas",
         kicker="2027 WALL CALENDAR", head="The Funniest Calendar for Animal Lovers",
         foot="Animal Zodiac · slim hanging calendar",
         title="Funny Animal Zodiac Calendar 2027 – Slim Wall Calendar, Gift for Animal Lovers",
         desc="12 hilarious party animals, one for every zodiac sign. Slim hanging wall calendar 2027 with US & Canadian holidays – a fun Christmas gift, Secret Santa idea or stocking stuffer for animal lovers and astrology fans."),
    # Retro Sunset cap — never name the game/brand it is styled after (trademarks)
    dict(src="05_Etsy_Photos/retro_cap/src/04.jpg", listing=4613453689, board="Christmas Gift Ideas",
         kicker="RETRO 80s EMBROIDERED CAP", head="Neon Sunset Vibes, Stitched on a Cap",
         foot="3 retro designs · 11 cap colors",
         title="Retro Sunset Embroidered Dad Hat – 80s Synthwave Palm Tree Cap, Gift for Gamers",
         desc="Neon sunsets, palm trees and 80s night-drive vibes, embroidered with real thread on a low profile dad hat. Choose Stay Golden, Neon Coast or Flamingo Sunset in 11 cap colors. A cool gift for gamers, retro wave fans and anyone who loves synthwave, Miami-style summer nights and vintage 80s aesthetic."),
    dict(src="free_shipping_badge/originals/4608931952.jpg", listing=4608931952, board="Christmas Gift Ideas", cover=0.5,
         kicker="COLORING BOOK FOR ADULTS", head="Cozy Moments to Color and Relax",
         foot="49 cozy home & garden scenes · 8.5 × 11 in",
         title="Cozy Moments Coloring Book for Adults – 49 Easy Cozy Home & Garden Scenes",
         desc="Slow down with 49 cozy home and garden scenes: snug reading corners, warm kitchens, knitted hats and blooming gardens. Easy bold line designs, one per page on thick paper – perfect for colored pencils. A relaxing Christmas gift for her, mom, grandma or any coloring lover, and a calm self-care activity for winter evenings."),
    # 17–19 = Kawaii pins made outside this script; pet ornament starts at 20 (num= keeps file names stable)
    # Pet photos in these pins are AI-generated examples -> schedule with isAiGenerated
    dict(num=20, src="pet_ornament/mockups/dog_golden_mockup.jpg", listing=4623800039, board="Personalized Photo Gifts",
         kicker="CUSTOM PET ORNAMENT", head="Your Pet's Photo on a Glass Ornament",
         foot="Name + year · clear glass · 3 in",
         title="Custom Pet Photo Ornament – Personalized Dog or Cat Christmas Ornament with Name",
         desc="Hang your best friend on the tree! Your dog's or cat's photo printed on a clear glass Christmas ornament with their name and the year. Upload your photo when you order. A sweet keepsake and Christmas gift for dog moms, cat dads and every pet lover. Free shipping to the USA and Canada."),
    dict(num=21, src="pet_ornament/mockups/dog_cat_duo_mockup.jpg", listing=4623800039, board="Christmas Gift Ideas",
         kicker="FOR DOG & CAT FAMILIES", head="Two Best Friends, One Ornament",
         foot="Two pets on one personalized ornament",
         title="Personalized Ornament with Two Pets – Custom Dog and Cat Photo Christmas Gift",
         desc="Dog and cat together on one ornament! Send a photo of your two pets and their names – we print them on a clear glass Christmas ornament. A cozy gift idea for pet families, dog and cat lovers, and a keepsake for the first Christmas in a new home."),
    dict(num=22, src="pet_ornament/mockups/dog_memorial_mockup.jpg", listing=4623800039, board="Christmas Gift Ideas",
         kicker="PET MEMORIAL GIFT", head="Forever in Our Hearts",
         foot="A gentle keepsake for a beloved pet",
         title="Pet Memorial Ornament with Photo – Dog or Cat Loss Keepsake, Sympathy Gift",
         desc="Remember a beloved dog or cat every Christmas. Their photo and name on a clear glass ornament with a short line like Forever in our hearts. A thoughtful pet loss sympathy gift for a friend, or a keepsake for your own tree. Free shipping to the USA and Canada."),
    dict(num=23, src="pet_ornament/mockups/cat_orange_mockup.jpg", listing=4623800039, board="Personalized Photo Gifts",
         kicker="GIFT FOR CAT LOVERS", head="Your Cat, Hanging on the Tree",
         foot="Upload photo · add name · we print & ship",
         title="Custom Cat Photo Ornament – Personalized Cat Christmas Ornament, Gift for Cat Mom",
         desc="Pick your favorite photo of your cat, add their name and a short line, and we print it on a 3 inch clear glass ornament. An easy personalized Christmas gift for cat moms, cat dads and every cat lover – ready to hang with a red ribbon. Free shipping to the USA and Canada."),
    # ---- Batch 2 (29.11–08.12, 12:00 + 20:30). Photos = the shop's own Etsy listing images (src_etsy/).
    # Order = schedule order: products with early Christmas cut-offs (portrait ornament 5.12, books/poster 8.12) go first.
    dict(num=24, src="pinterest_pins/src_etsy/4612596949_3.jpg", listing=4612596949, board="Personalized Photo Gifts",
         kicker="CUSTOM PORTRAIT ORNAMENT", head="Your Photo, Painted as an Ornament",
         foot="We paint the portrait · names + year",
         title="Custom Portrait Christmas Ornament from Photo – Personalized Couple Keepsake",
         desc="Send us your favorite photo and we turn it into a soft painted portrait on a clear glass Christmas ornament, with your names and the year. A romantic gift for couples, a first Christmas keepsake or a gift for parents and grandparents. Up to 4 people or pets. Free shipping to the USA and Canada."),
    dict(num=25, src="pinterest_pins/src_etsy/4619413538_2.jpg", listing=4619413538, board="Christmas Gift Ideas",
         kicker="ACTIVITY BOOK FOR KIDS 3–5", head="50 Christmas Activities for Little Ones",
         foot="Coloring · mazes · tracing · counting",
         title="Christmas Activity Book for Kids Ages 3-5 – 50 Coloring, Maze and Tracing Pages",
         desc="Keep little hands busy all December! 50 Christmas activities for preschoolers: coloring pages, mazes, tracing, counting, matching and dot-to-dot with Santa, reindeer and snowmen. Printed workbook in 3 sizes. A sweet stocking stuffer and Christmas Eve box idea for kids ages 3 to 5."),
    dict(num=26, src="pinterest_pins/src_etsy/4620971144_4.jpg", listing=4620971144, board="Personalized Photo Gifts",
         kicker="PERSONALIZED PHOTO CALENDAR", head="12 Months of Your Family Memories",
         foot="Your photos · your dates · 2027",
         title="Personalized Family Photo Calendar 2027 – Custom Wall Calendar with Your Photos",
         desc="Turn this year's best family photos into a 2027 wall calendar. One photo for every month, your own captions, birthdays and special dates printed in. A heartfelt Christmas gift for grandma, grandpa and mom that they will look at all year long. Free shipping to the USA and Canada."),
    dict(num=27, src="pinterest_pins/src_etsy/4611405820_2.jpg", listing=4611405820, board="Christmas Gift Ideas",
         kicker="COLORING BOOK FOR ADULTS", head="52 Cozy Scenes to Slow Down With",
         foot="Easy bold lines · 8.5 × 11 in paperback",
         title="Cozy Coloring Book for Adults – 52 Easy Home and Garden Scenes, Relaxing Gift",
         desc="Warm kitchens, reading nooks, knitted hats and little gardens: 52 cozy coloring pages with easy bold lines, one large design per page. A relaxing printed coloring book for winter evenings and a lovely Christmas gift for her, mom, grandma or any coloring lover."),
    dict(num=28, src="pinterest_pins/src_etsy/4613955482_2.jpg", listing=4613955482, board="Wall Art & Metal Prints",
         kicker="CUSTOM FRAMED PHOTO POSTER", head="Your Photo, Beautifully Framed",
         foot="With your names and special date",
         title="Custom Framed Photo Poster with Names and Date – Personalized Family Wall Art",
         desc="Your favorite photo printed as a framed poster with your family name and a special date. A meaningful gift for couples, anniversaries, weddings and family Christmas. Send your photo, add names and date, and we print and frame it for you."),
    dict(num=29, src="pinterest_pins/src_etsy/4612755942_2.jpg", listing=4612755942, board="Christmas Gift Ideas",
         kicker="FIRST CHRISTMAS MARRIED", head="Our First Christmas as Mr & Mrs",
         foot="Glass heart ornament · your names + year",
         title="Our First Christmas as Mr and Mrs Ornament 2026 – Personalized Newlywed Gift",
         desc="Celebrate your first Christmas as husband and wife! A clear glass heart ornament with gold details, your names and the year. A keepsake gift for newlyweds, a wedding gift for the couple, or a sweet surprise for your spouse. Free shipping to the USA and Canada."),
    dict(num=30, src="pinterest_pins/src_etsy/4612596949_6.jpg", listing=4612596949, board="Christmas Gift Ideas",
         kicker="GIFT FOR COUPLES", head="Your Love Story on the Tree",
         foot="Painted portrait from your photo",
         title="Personalized Couple Portrait Ornament – Custom Christmas Gift for Him or Her",
         desc="A painted portrait of the two of you, made from your own photo and printed on a glass Christmas ornament with your names. A romantic Christmas gift for your boyfriend, girlfriend, husband or wife, and a keepsake you will hang every year."),
    dict(num=31, src="pinterest_pins/src_etsy/4608931952_2.jpg", listing=4608931952, board="Christmas Gift Ideas",
         kicker="EASY COLORING FOR ADULTS", head="One Big Cozy Design per Page",
         foot="49 scenes · thick paper · 8.5 × 11 in",
         title="Easy Coloring Book for Adults and Seniors – Cozy Moments, Large Simple Designs",
         desc="Big, simple, cozy designs that are easy to finish in one evening: armchairs, plants, mugs, knitted hats and more. 49 pages, one design per page, printed on thick paper. A calming gift for beginners, seniors, moms and grandmas who love to color."),
    dict(num=32, src="pinterest_pins/src_etsy/4613295284_7.jpg", listing=4613295284, board="Christmas Gift Ideas",
         kicker="MATCHING FAMILY MUGS", head="A Mug with Every Initial",
         foot="Your letter + name · gold or red plaid",
         title="Personalized Christmas Mug with Initial and Name – Matching Family Mugs",
         desc="Pick an initial and a name for every family member and make a set of matching Christmas mugs. Gold or red plaid style, 11 oz white ceramic mug. A cozy stocking stuffer, gift for teachers and coworkers, and a cute Christmas morning tradition."),
    dict(num=33, src="pinterest_pins/src_etsy/4619413538_3.jpg", listing=4619413538, board="Christmas Gift Ideas",
         kicker="SCREEN-FREE HOLIDAY FUN", head="Mazes, Tracing and Coloring for Christmas",
         foot="50 activities · ages 3 to 5",
         title="Preschool Christmas Workbook – Coloring, Tracing and Counting Activities for Kids",
         desc="Screen-free fun for the holidays: a Christmas workbook for kids ages 3 to 5 with coloring, letter and number tracing, counting, mazes and matching games. Great for Christmas break, long car rides and the Christmas Eve box."),
    dict(num=34, src="pinterest_pins/src_etsy/4619719883_3.jpg", listing=4619719883, board="Custom Christmas Cards",
         kicker="PHOTO CHRISTMAS CARDS", head="Any Photo You Love, on Your Cards",
         foot="Family · couples · pets · kids",
         title="Personalized Photo Christmas Cards – Family, Couple or Pet Photo, Pack of 10",
         desc="Family, couple, kids or your pet: send any photo you love and we print it on folded 5x7 Christmas cards with your own greeting inside. Pack of 10 with envelopes. Easy custom holiday cards and New Year greetings for family and friends."),
    dict(num=35, src="pinterest_pins/src_etsy/4613955482_5.jpg", listing=4613955482, board="Personalized Photo Gifts",
         kicker="PERSONALIZED GIFT IDEA", head="The Perfect Personal Gift",
         foot="For family · anniversary · couples",
         title="Personalized Family Photo Poster in a Frame – Christmas, Wedding or Anniversary Gift",
         desc="One photo, endless meaning: a framed poster with your photo, names and date. For family Christmas, a wedding or an anniversary gift for your partner or parents. We print it from the photo you send and ship it ready to hang."),
    dict(num=36, src="pinterest_pins/src_etsy/4611960140_6.jpg", listing=4611960140, board="Christmas Gift Ideas",
         kicker="NAME ORNAMENTS 2026", head="One for Every Family Member",
         foot="Initial + name + year · acrylic",
         title="Personalized Name Ornament 2026 – Initial Christmas Ornament for the Whole Family",
         desc="A bright acrylic Christmas ornament with a gold initial in a little Santa hat, a name and the year. Make one for every family member, for baby's first Christmas or as a stocking stuffer. Free shipping to the USA and Canada."),
    dict(num=37, src="pinterest_pins/src_etsy/4612755942_5.jpg", listing=4612755942, board="Christmas Gift Ideas",
         kicker="WEDDING KEEPSAKE", head="A Keepsake for Your First Christmas Together",
         foot="Personalized Mr & Mrs heart ornament",
         title="Mr and Mrs Christmas Ornament – First Christmas Married Keepsake with Names",
         desc="A clear glass heart ornament for your first Christmas married, with your names and the year in gold. A beautiful keepsake for newlyweds and a thoughtful wedding or engagement gift for the happy couple."),
    dict(num=38, src="pinterest_pins/src_etsy/4613191071_6.jpg", listing=4613191071, board="Personalized Photo Gifts",
         kicker="CUSTOM LATTE MUG 17 OZ", head="Your Own Words on a Christmas Mug",
         foot="Tall latte mug · holly wreath design",
         title="Personalized Christmas Latte Mug 17oz – Custom Text Holly Wreath Mug, Cozy Gift",
         desc="A tall 17 oz latte mug with a holly Christmas wreath and your own text: a name, a greeting or a family wish. A cozy gift for coffee and cocoa lovers, mom, grandma or a coworker, and a sweet stocking stuffer."),
    dict(num=39, src="pinterest_pins/src_etsy/4611879729_6.jpg", listing=4611879729, board="Christmas Gift Ideas",
         kicker="WHITE ELEPHANT GIFT IDEA", head="A Funny Wish for Every Month of 2027",
         foot="12 zodiac party animals · slim calendar",
         title="Funny Wall Calendar 2027 – Zodiac Party Animals, White Elephant Gift Idea",
         desc="Goofy party animals for every zodiac sign and a funny wish every month: this slim hanging 2027 calendar makes everyone smile. With US and Canadian holidays. A great Secret Santa, white elephant or office gift for animal lovers."),
    dict(num=40, src="pinterest_pins/src_etsy/4620971144_3.jpg", listing=4620971144, board="Personalized Photo Gifts",
         kicker="HOW IT WORKS", head="Order Your Family Calendar in 3 Steps",
         foot="Personalize · send 13 photos · approve",
         title="Custom Family Photo Calendar 2027 – Easy to Order, Gift for Grandparents",
         desc="Order and personalize, send us 13 photos, approve your free digital proof – and we print your 2027 family photo calendar. An easy, meaningful Christmas gift for grandparents, parents and the whole family."),
    dict(num=41, src="pinterest_pins/src_etsy/4613295284_4.jpg", listing=4613295284, board="Christmas Gift Ideas",
         kicker="PERSONALIZED INITIAL MUG", head="Your Letter and Name in Gold",
         foot="Printed on both sides · 11 oz",
         title="Gold Initial Christmas Mug with Name – Personalized Gift for Her, Stocking Stuffer",
         desc="A gold initial with festive greenery and the name of your choice, printed on both sides of an 11 oz ceramic mug. A personalized Christmas gift for her, a teacher gift or a cute stocking stuffer."),
    dict(num=42, src="pinterest_pins/src_etsy/4619719883_4.jpg", listing=4619719883, board="Custom Christmas Cards",
         kicker="WHAT'S IN YOUR PACK", head="10 Photo Cards + 10 Envelopes",
         foot="One photo · your text inside",
         title="Custom Christmas Photo Cards Pack of 10 with Envelopes – Personalized Holiday Cards",
         desc="Everything you need for this year's Christmas greetings: 10 identical folded photo cards with your picture and your own message inside, plus 10 envelopes. Personalized holiday cards for family and friends, shipped to your door."),
    dict(num=43, src="pinterest_pins/src_etsy/4611960140_2.jpg", listing=4611960140, board="Christmas Gift Ideas",
         kicker="STOCKING STUFFER IDEA", head="A Little Ornament with Their Name",
         foot="Personalized initial ornament · 2026",
         title="Personalized Initial Ornament with Name 2026 – Kids Christmas Ornament, Stocking Stuffer",
         desc="A cheerful name ornament with a gold initial wearing a red Santa hat, plus the name and year 2026. A small personalized gift for kids, grandkids, friends and coworkers – perfect for stockings and gift toppers."),
    # Cozy Moments digital PDF (23.11, slot 16:30). Artwork made with AI tools -> isAiGenerated
    dict(num=44, src="cozy_moments/03_Etsy/Digital_listing/01_main.jpg", listing=4624058793, board="Christmas Gift Ideas",
         cover=0.5, kicker="PRINTABLE COLORING BOOK", head="50 Cozy Coloring Pages to Print at Home",
         foot="Instant PDF download · US Letter & A4",
         title="Cozy Coloring Pages for Adults – 50 Easy Printable Coloring Book PDF, Instant Download",
         desc="Slow down with 50 cozy coloring pages: warm mugs, sleepy pets, plants by the window and snug rooms, drawn with bold, easy lines. Download the PDF right after purchase, print at home in US Letter or A4 and color again and again. A relaxing screen-free activity and a last-minute printable stocking stuffer."),
    dict(num=45, src="cozy_moments/03_Etsy/Digital_listing/02_peek_inside.jpg", listing=4624058793, board="Christmas Gift Ideas",
         cover=0.5, kicker="EASY COLORING FOR ADULTS", head="Bold, Easy Lines – Print and Relax",
         foot="50 pages · instant download · print again and again",
         title="Easy Hygge Coloring Pages for Adults and Seniors – Printable PDF, Bold Simple Designs",
         desc="Big, simple designs that are easy to finish in one evening: cozy rooms, kitchen shelves, fruit, pets and a peaceful garden. 50 printable pages in one PDF, US Letter and A4, one design per page. Great for beginners, seniors and anyone who wants a calm break from screens this winter."),
    # Activity book digital PDF (23.11, slot 16:30). Cover/certificate art made with AI tools -> isAiGenerated
    dict(num=46, src="раб.тетрать 1/digital/etsy/01_main.jpg", listing=4624076778, board="Christmas Gift Ideas",
         cover=0.5, kicker="PRINTABLE · AGES 3–5", head="Christmas Activity Book to Print at Home",
         foot="50 pages · instant PDF download · US Letter & A4",
         title="Printable Christmas Activity Book for Kids 3-5 – Preschool Worksheets PDF, Instant Download",
         desc="50 Christmas activity pages for preschoolers: coloring, tracing, mazes, counting, matching and dot to dot. Download the PDF right after purchase and print at home in US Letter or A4. Screen-free fun for Christmas break, long car rides and the Christmas Eve box, plus a Christmas Champion certificate."),
    dict(num=47, src="раб.тетрать 1/digital/etsy/02_peek_inside.jpg", listing=4624076778, board="Christmas Gift Ideas",
         cover=0.5, kicker="CHRISTMAS EVE BOX IDEA", head="Mazes, Tracing and Coloring for Little Hands",
         foot="Print only the pages you need · again and again",
         title="Christmas Preschool Worksheets – Tracing, Mazes, Counting and Coloring Pages PDF",
         desc="Keep little hands busy this Christmas: trace the candy canes, help the reindeer through the maze, count the gingerbread men and color Santa. 50 printable pages for ages 3-5 in one PDF, US Letter and A4. A last-minute printable stocking stuffer for preschool, homeschool and holiday travel."),
    # 'Last minute' digital batch 48-71 (7.12-20.12): 7-8.12 at 16:30, 9-18.12 at 12:00+20:30, 19-20.12 at 12:00.
    # Sources: src_digital/ (make_digital_sources.py) + listing photos. AI art in all three books -> isAiGenerated
    dict(num=48, src='pinterest_pins/src_digital/kaw_ba_dog.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='PRINT AT HOME · INSTANT PDF', head='Cute Christmas Coloring Pages for Kids',
         foot='51 kawaii animals · US Letter & A4',
         title='Cute Christmas Coloring Pages for Kids – 51 Kawaii Animals, Printable PDF',
         desc='Print it, color it, hang it on the fridge! 51 cute kawaii animals with Christmas, winter and New Year scenes. Instant PDF download in US Letter and A4, ready a minute after purchase. Perfect for Christmas break, the Christmas Eve box and a last-minute printable stocking stuffer.'),
    dict(num=49, src='pinterest_pins/src_digital/cozy_grid1.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='LAST-MINUTE GIFT · NO SHIPPING', head='Cozy Coloring Pages You Can Print Tonight',
         foot='50 pages · instant PDF · US Letter & A4',
         title='Last Minute Gift for Mom – Cozy Coloring Pages for Adults, Printable PDF',
         desc='Too late for shipping? Download 50 cozy coloring pages right now and print at home: snug rooms, sleepy pets, a peaceful garden and warm mugs. Bold, easy lines for relaxing evenings. A thoughtful last-minute gift for mom, grandma or a friend who loves to color.'),
    dict(num=50, src='pinterest_pins/src_digital/act_grid1.jpg', listing=4624076778, board='Christmas Gift Ideas',
         kicker='PRESCHOOL · AGES 3–5', head='Christmas Worksheets to Print at Home',
         foot='Coloring · mazes · counting · tracing',
         title='Christmas Worksheets for Preschool – Printable Activity Pages PDF, Ages 3-5',
         desc='Keep little hands busy over the holidays: color Santa, help the elf through the maze, match the presents and trace numbers 1 to 5. 50 printable Christmas activity pages in one PDF, US Letter and A4. Instant download, print only the pages you need.'),
    dict(num=51, src='pinterest_pins/src_digital/kaw_grid1.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='CHRISTMAS EVE BOX IDEA', head='Kawaii Animal Coloring Pages for Christmas Eve',
         foot='Instant PDF download · print at home',
         title='Christmas Eve Box Idea – Kawaii Animal Coloring Pages, Printable PDF',
         desc='Add a coloring book to the Christmas Eve box in one minute: download, print and wrap. 51 cute kawaii animals on sleds, trains and ice skates, one big design per page. US Letter and A4 PDF files, bold lines that are easy for little hands.'),
    dict(num=52, src='pinterest_pins/src_digital/cozy_hero1.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='EASY COLORING FOR ADULTS', head='Hygge Coloring Pages for Calm Winter Evenings',
         foot='Bold, easy lines · print again and again',
         title='Hygge Coloring Pages for Adults – Cozy Room Scenes, Printable PDF',
         desc='Make a cup of tea and color something cozy. 50 hygge scenes with armchairs, plants, rugs and sleepy cats, drawn with bold and easy lines. Instant PDF download in US Letter and A4, print your favorites again and again. A calm, screen-free winter hobby.'),
    dict(num=53, src='pinterest_pins/src_digital/act_hero1.jpg', listing=4624076778, board='Christmas Gift Ideas',
         kicker='SCREEN-FREE FUN', head='Christmas Mazes for Little Kids',
         foot='Instant PDF · 50 activities · ages 3–5',
         title='Christmas Mazes for Kids – Printable Preschool Activity Book PDF',
         desc="Help Santa's sleigh find the chimney, guide the star to the top of the tree and lead the reindeer home. Easy Christmas mazes plus coloring, counting and tracing pages for ages 3-5. Instant PDF download, US Letter and A4, perfect for Christmas break."),
    dict(num=54, src='pinterest_pins/src_digital/kaw_ba_goat.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='CHRISTMAS BREAK ACTIVITY', head='Print, Color and Hang on the Fridge',
         foot='51 cute designs · instant download',
         title='Christmas Break Activity for Kids – Printable Kawaii Coloring Book PDF',
         desc='A happy goat decorating the tree, a panda on a toy train, a fox in a wreath: 51 kawaii Christmas animals to color over the winter break. Download the PDF instantly and print at home, US Letter or A4. Great for kids, teens and grown-ups who love cute things.'),
    dict(num=55, src='pinterest_pins/src_digital/cozy_hero2.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='CAT & DOG LOVERS', head='Cozy Coloring Pages with Sleepy Pets',
         foot='50 printable pages · US Letter & A4',
         title='Cozy Coloring Book with Cats and Dogs – Printable Coloring Pages for Adults',
         desc='Cats napping on blankets, a puppy in a sweater, pets curled up by the door: cozy coloring pages for animal lovers. 50 printable pages with bold, easy lines in one PDF, US Letter and A4. Download instantly and color a little calm every evening.'),
    dict(num=56, src='pinterest_pins/src_digital/act_fan.jpg', listing=4624076778, board='Christmas Gift Ideas',
         kicker='LAST-MINUTE STOCKING STUFFER', head='Printable Christmas Activity Book for Kids',
         foot='Download · print · wrap · done',
         title='Last Minute Stocking Stuffer for Kids – Printable Christmas Activity Book',
         desc='No time for shipping? Download this Christmas activity book, print it at home and tuck it into a stocking. 50 pages of coloring, mazes, dot to dot, matching and tracing for ages 3-5, plus a Christmas Champion certificate. US Letter and A4 PDF.'),
    dict(num=57, src='digital/kawaii/etsy/updated/etsy_2_inside.jpg', listing=4623325332, board='Christmas Gift Ideas', cover=0.5,
         kicker='51 CUTE DESIGNS', head='Kawaii Christmas Animals to Color',
         foot='US Letter & A4 · instant PDF',
         title='Kawaii Christmas Coloring Book PDF – 51 Cute Animals, Instant Download',
         desc='Puppies with presents, a skating tiger, a raccoon on a sled and a cozy bear with cocoa: 51 kawaii Christmas animals in one printable coloring book. One large design per page, bold clean lines. Download instantly in US Letter and A4.'),
    dict(num=58, src='pinterest_pins/src_digital/cozy_fan.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='GIFT FOR GRANDMA', head='A Calm Coloring Book She Can Print Today',
         foot='Easy, bold lines · 50 cozy scenes',
         title='Printable Coloring Book for Seniors – Easy Cozy Coloring Pages, Gift for Grandma',
         desc='Big, simple, cozy pictures that are easy on the eyes: fireplaces, gardens, kitchens and sleepy pets. 50 printable coloring pages for seniors, beginners and anyone who wants to relax. Instant PDF download in US Letter and A4 – a lovely last-minute gift.'),
    dict(num=59, src='раб.тетрать 1/digital/etsy/05_themes.jpg', listing=4624076778, board='Christmas Gift Ideas', cover=0.5,
         kicker='10 FUN THEMES', head='Early Learning Fun for Christmas Break',
         foot='Counting · letters · matching · mazes',
         title='Christmas Learning Activities for Preschoolers – Printable Workbook PDF',
         desc='Ten playful themes in one Christmas workbook: color friends, trace lines, count 1 to 5, mazes, look and match, puzzles and dots, letters and numbers. 50 printable pages for ages 3-5 that build fine motor skills and early math. Instant PDF download.'),
    dict(num=60, src='pinterest_pins/src_digital/kaw_fan.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='PRINTABLE GIFT IDEA', head='A Coloring Book You Can Gift in a Minute',
         foot='51 kawaii animals · bonus cover JPG',
         title='Printable Christmas Gift for Kids – Kawaii Coloring Book PDF, Instant Download',
         desc='Forgot a small gift? Download this kawaii coloring book, print the cover and a few pages, tie them with a ribbon – done! 51 cute Christmas and winter animals, US Letter and A4 PDF files plus the cover image. A sweet last-minute present for kids.'),
    dict(num=61, src='cozy_moments/03_Etsy/Digital_listing/04_how_it_works.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='HOW IT WORKS', head='Buy, Print and Relax in 5 Minutes',
         foot='Instant PDF download · no shipping',
         title='Instant Download Coloring Book for Adults – Print at Home Cozy Coloring Pages',
         desc='Buy, download and print in minutes: 50 cozy coloring pages in US Letter and A4. No shipping, no waiting – just grab your pencils and relax tonight. Bold, easy lines for beginners and a calm break from screens during the busy holiday season.'),
    dict(num=62, src='pinterest_pins/src_digital/act_grid2.jpg', listing=4624076778, board='Christmas Gift Ideas',
         kicker='FINE MOTOR SKILLS', head='Christmas Tracing and Counting Pages',
         foot='Ages 3–5 · print at home',
         title='Christmas Tracing Worksheets and Counting Pages – Printable Preschool PDF',
         desc='Trace snowflake paths and candy canes, match presents to numbers, find the shadows and connect the dots. Christmas worksheets that help 3-5 year olds practice pencil control and early math. 50 printable pages, US Letter and A4, instant download.'),
    dict(num=63, src='pinterest_pins/src_digital/kaw_grid2.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='WINTER COLORING FUN', head='Snowy Animal Coloring Pages for Kids',
         foot='51 designs · US Letter & A4',
         title='Winter Coloring Pages for Kids – Cute Animals in the Snow, Printable PDF',
         desc='Penguins building a snowman, a bear with hot cocoa, puppies and kittens in the snow: cute winter coloring pages that last all season. 51 kawaii designs in a printable PDF, US Letter and A4. Print as many times as you like for the whole family.'),
    dict(num=64, src='pinterest_pins/src_digital/cozy_grid2.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='SCREEN-FREE EVENINGS', head='Cozy Winter Coloring Pages for Adults',
         foot='Knit hats · fireplace · rainy windows',
         title='Winter Coloring Pages for Adults – Cozy Fireplace, Knits and Rainy Window Scenes',
         desc='Fireplace, knitted socks, a rainy window and a warm hat with mittens: cozy winter scenes to color on long evenings. 50 printable coloring pages with bold, easy lines. Instant PDF download in US Letter and A4 – print, color and unwind.'),
    dict(num=65, src='pinterest_pins/src_digital/act_hero2.jpg', listing=4624076778, board='Christmas Gift Ideas',
         kicker='BONUS CERTIFICATE', head='Finish the Book, Become a Christmas Champion',
         foot='50 activities · ages 3–5',
         title='Christmas Activity Book with Certificate – Printable Preschool Workbook PDF',
         desc='When the last page is done, your little one gets a Christmas Champion certificate! 50 printable Christmas activities for ages 3-5: coloring, mazes, counting, letters and dot to dot. Instant PDF download in US Letter and A4.'),
    dict(num=66, src='pinterest_pins/src_digital/kaw_ba_panda.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='FOR KIDS, TEENS & ADULTS', head='Cute Coloring Pages Everyone Loves',
         foot='Instant download · print again and again',
         title='Kawaii Coloring Pages for Teens and Kids – Christmas Animals PDF, Print at Home',
         desc='Cute is for everyone! 51 kawaii Christmas animals with bold, clean lines that kids, teens and adults enjoy coloring together. Instant PDF download in US Letter and A4 – print your favorites again for a family coloring night.'),
    dict(num=67, src='pinterest_pins/src_digital/cozy_hero3.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='PEACEFUL GARDEN SCENES', head='Relaxing Coloring Pages to Print',
         foot='50 pages · instant download',
         title='Relaxing Coloring Pages for Adults – Garden, Home and Cottage Scenes PDF',
         desc='A garden gazebo, a cottage with flowers, plants by the window: relaxing scenes with bold, easy lines. 50 printable coloring pages for adults and beginners in one PDF, US Letter and A4. Download now, color tonight.'),
    dict(num=68, src='раб.тетрать 1/digital/etsy/04_how_it_works.jpg', listing=4624076778, board='Christmas Gift Ideas',
         kicker='NO SHIPPING NEEDED', head='Ready to Print in One Minute',
         foot='Instant PDF · US Letter & A4',
         title='Instant Download Christmas Activities for Kids – Print at Home Worksheets',
         desc='Still need something for the Christmas break? This activity book is ready a minute after purchase: download the PDF, print at home and play. 50 Christmas pages for ages 3-5 with mazes, coloring, counting and tracing.'),
    dict(num=69, src='digital/kawaii/etsy/updated/etsy_3_how_it_works.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='STILL ON TIME FOR CHRISTMAS', head='Download Now, Color Tonight',
         foot='51 kawaii animals · no shipping',
         title='Last Minute Christmas Activity for Kids – Kawaii Coloring Pages Instant PDF',
         desc='Shipping deadlines passed? This one is still on time: download 51 kawaii Christmas coloring pages, print at home and color tonight. US Letter and A4 PDF files, bold lines for little hands. A happy, screen-free activity for the days before Christmas.'),
    dict(num=70, src='cozy_moments/03_Etsy/Digital_listing/05_extra_pages.jpg', listing=4624058793, board='Christmas Gift Ideas',
         kicker='STILL ON TIME FOR CHRISTMAS', head='A Printable Gift for Coloring Lovers',
         foot='50 pages + bonus color cover',
         title='Last Minute Printable Gift – Cozy Coloring Book for Adults with Bonus Cover',
         desc='Print the color cover, add a few pages and a box of pencils – a lovely gift ready in minutes. 50 cozy coloring pages plus title, How to Print and color test pages. Instant PDF download in US Letter and A4.'),
    dict(num=71, src='pinterest_pins/src_digital/kaw_hero1.jpg', listing=4623325332, board='Christmas Gift Ideas',
         kicker='CHRISTMAS EVE ACTIVITY', head='Cozy Christmas Coloring for the Whole Family',
         foot='Instant PDF · US Letter & A4',
         title='Christmas Eve Coloring Pages for Family – Kawaii Animals Printable PDF',
         desc='A hedgehog under the Christmas tree, stockings by the fireplace, friends around a snowman: cozy Christmas coloring for the whole family on Christmas Eve. 51 kawaii designs in a printable PDF, instant download, US Letter and A4.'),
    # 76–81: printable Funny Animal Zodiac Calendar 2027 (27.11). Sources: src_digital/zod_*.jpg rendered by
    # digital/zodiac_calendar (cover, month tops, listing photos). AI art -> isAiGenerated
    dict(num=76, src='pinterest_pins/src_digital/zod_cover.jpg', listing=4626863490, board='Christmas Gift Ideas',
         kicker='PRINTABLE 2027 CALENDAR', head='The Funniest Calendar of 2027',
         foot='Instant PDF · US Letter & A4 · 14 pages',
         title='Funny Animal Zodiac Calendar 2027 – Printable Wall Calendar PDF, Instant Download',
         desc='Twelve hilarious party animals, one for every zodiac sign, and a funny, positive wish for every month. A printable 2027 wall calendar: download the PDF, print at home in US Letter or A4 and hang it on the wall, fridge or office board. A fun white elephant or Secret Santa gift for animal lovers.'),
    dict(num=77, src='pinterest_pins/src_digital/zod_twelve.jpg', listing=4626863490, board='Christmas Gift Ideas',
         kicker='12 PARTY ANIMALS', head='A Zodiac Animal for Every Month',
         foot='Capricorn goat to Sagittarius horse',
         title='2027 Zodiac Calendar Printable – 12 Funny Animals, Monthly Wall Calendar PDF',
         desc='A tongue-out Capricorn goat, a splashing Aquarius otter, a roaring Leo lion and a party-hat Sagittarius horse: a funny zodiac animal on every page of this printable 2027 calendar. 14 pages with a festive cover and a year-at-a-glance bonus. Instant PDF download, US Letter and A4.'),
    dict(num=78, src='pinterest_pins/src_digital/zod_m07.jpg', listing=4626863490, board='Christmas Gift Ideas',
         kicker='WHITE ELEPHANT GIFT IDEA', head='Make Your Coworkers Laugh All Year',
         foot='Printable 2027 calendar · instant download',
         title='Funny White Elephant Gift – Printable 2027 Animal Calendar for the Office',
         desc='Looking for a white elephant or Secret Santa gift that everyone wants? This funny animal zodiac calendar 2027 makes the whole office smile every month. Print the PDF at home or at a print shop, US Letter or A4, and gift it the same day.'),
    dict(num=79, src='pinterest_pins/src_digital/zod_main.jpg', listing=4626863490, board='Christmas Gift Ideas',
         kicker='LAST-MINUTE GIFT', head='Print It Tonight, Gift It Tomorrow',
         foot='Instant PDF · no shipping, no waiting',
         title='Last Minute Christmas Gift – Printable 2027 Calendar with Funny Animals',
         desc='Too late for shipping? Download this funny animal zodiac calendar 2027 right after purchase, print it at home and wrap it up. 14 printable pages in US Letter and A4 – a quick, happy gift for friends, teachers, coworkers and animal lovers.'),
    dict(num=80, src='pinterest_pins/src_digital/zod_m12.jpg', listing=4626863490, board='Christmas Gift Ideas',
         kicker='NEW YEAR 2027', head='Start 2027 with a Smile',
         foot='Funny zodiac wall calendar · PDF',
         title='Printable 2027 Wall Calendar – Funny Animals, Start the New Year with a Smile',
         desc='Still need a calendar for 2027? Print this funny animal zodiac calendar at home: a party animal and a cheerful wish for every month, clear monthly grid with room to write, plus a 2027 year-at-a-glance page. Instant PDF download, US Letter and A4.'),
    dict(num=81, src='pinterest_pins/src_digital/zod_m05.jpg', listing=4626863490, board='Christmas Gift Ideas',
         kicker='FOR ASTROLOGY LOVERS', head="What's Your Zodiac Animal?",
         foot='12 signs · 12 funny wishes · 2027',
         title='Zodiac Gift for Astrology Lovers – Funny Animal Calendar 2027 Printable',
         desc='Is your friend a moo-d Taurus bull, a cheeky Leo lion or a party Sagittarius horse? This printable 2027 calendar gives every zodiac sign its own funny animal and a positive wish for the month. A fun astrology gift, instant PDF download in US Letter and A4.'),
    # 82–87: 100 Vintage Christmas Gift Tags printable PDF (27.11). Sources: digital/gift_tags/listing (photos 4:3,
    # square crop via cover). AI art -> isAiGenerated
    dict(num=82, src='digital/gift_tags/listing/01_main.jpg', cover=0.5, listing=4627065765, board='Christmas Gift Ideas',
         kicker='PRINTABLE GIFT TAGS', head='100 Vintage Christmas Gift Tags',
         foot='Instant PDF · US Letter & A4 · print at home',
         title='100 Printable Christmas Gift Tags – Vintage Christmas Tags PDF, Instant Download',
         desc='Make every present look like an old-fashioned Christmas card: 100 vintage gift tags with red holly, glowing lanterns and snowy villages, each with a To / From line. 90 color tags, 9 tags to color and a bonus blank design. Print at home in US Letter or A4, cut and tie with twine.'),
    dict(num=83, src='digital/gift_tags/listing/02_gift_from_santa.jpg', cover=0.5, listing=4627065765, board='Christmas Gift Ideas',
         kicker='FROM SANTA TAGS', head='Gifts Straight from the North Pole',
         foot='From Santa · From the Elves · From Mrs. Claus',
         title='Printable From Santa Gift Tags – Vintage Christmas Tags for Kids Presents',
         desc='Keep the magic alive on Christmas morning: printable gift tags From Santa, From the North Pole, From the Elves and From Mrs. Claus, plus Do Not Open Until Christmas. Part of a 100 vintage Christmas gift tag set, instant PDF download, US Letter and A4.'),
    dict(num=84, src='digital/gift_tags/listing/03_gift_for_mom.jpg', cover=0.5, listing=4627065765, board='Christmas Gift Ideas',
         kicker='FOR EVERYONE ON YOUR LIST', head='A Gift Tag for Every Family Member',
         foot='Mom · Dad · Grandma · Sister · Teacher · Boss',
         title='Christmas Gift Tags for Family – Mom, Dad, Grandma, Sister, Teacher, Printable',
         desc='For Mom, For Dad, For Grandma, For My Sister, For My Mother-in-Law, For My Teacher, For My Boss and many more: vintage Christmas gift tags with a name for everyone on your list. 100 printable tags in one PDF, instant download, US Letter and A4.'),
    dict(num=85, src='digital/gift_tags/listing/04_all_100.jpg', listing=4627065765, board='Christmas Gift Ideas',
         kicker='ALL IN ONE PDF', head='Wrap Every Present on Your List',
         foot='90 color tags · 9 to color · bonus blank',
         title='Vintage Christmas Gift Tags Bundle – 100 Printable Tags, To From Labels PDF',
         desc='One download, gift tags for the whole season: 90 full-color vintage Christmas tags on 10 sheets, 9 tags for kids to color and a bonus page of blank tags. Thin cut lines and a how-to-print page included. Instant PDF, US Letter and A4, print as many as you need.'),
    dict(num=86, src='digital/gift_tags/listing/07_kids_color.jpg', listing=4627065765, board='Christmas Coloring Pages',
         kicker='CHRISTMAS CRAFT FOR KIDS', head='Kids Color Their Own Gift Tags',
         foot='Printable coloring tags · instant PDF',
         title='Christmas Coloring Gift Tags for Kids – Printable Color Your Own Tags',
         desc='A cozy December craft: kids color their own Christmas gift tags and tie them to presents for the family. 9 coloring tags plus 90 vintage color tags in one printable PDF. Instant download, US Letter and A4 – print, color, cut and wrap.'),
    dict(num=87, src='digital/gift_tags/listing/06_from_santa.jpg', listing=4627065765, board='Christmas Gift Ideas',
         kicker='LAST-MINUTE WRAPPING', head='Out of Gift Tags? Print Them Tonight',
         foot='Instant download · no shipping, no waiting',
         title='Last Minute Christmas Gift Tags – Printable Vintage Tags, Instant Download',
         desc='Wrapping on Christmas Eve and no gift tags left? Download 100 vintage Christmas tags right after purchase, print them at home on cardstock and finish wrapping tonight. From Santa, family names, classic greetings and kids coloring tags. US Letter and A4 PDF.'),
    # 88-93: Letter from Santa & Christmas Eve Kit PDF (28.11). Ad photos: AI scenes (people!) with our real pages
    # composited (digital/santa_kit/ads). isAiGenerated; isAiGeneratedPerson for 88, 89, 91 (child's hand), see santa_batch.json
    dict(num=88, src='digital/santa_kit/ads/girl_letter_ad_x4.jpg', listing=4627151772, board='Christmas Gift Ideas',
         kicker='PRINTABLE LETTER FROM SANTA', head='Make Christmas Morning Magical',
         foot="Type your child's name · print at home tonight",
         title="Letter from Santa Printable with Your Child's Name – Christmas Eve Kit PDF",
         desc="Watch their face light up: a vintage letter from Santa with your child's name typed right into the PDF, plus an Official Nice List certificate, a North Pole envelope, Christmas Eve box labels, Santa's magic key and reindeer food labels. 10 printable pages, instant download, US Letter and A4."),
    dict(num=89, src='digital/santa_kit/ads/v3_ad_square_2000.jpg', listing=4627151772, board='Christmas Gift Ideas',
         kicker='FOR EVERY GRANDCHILD', head='A Letter from Santa for Every Grandchild',
         foot="Type each name · print as many as you need",
         title="Personalized Letter from Santa for Grandkids – Printable, Type Each Name",
         desc="One kit for all the grandkids: type each child's name into Santa's letter and the Nice List certificate, print at home and hand them out on Christmas Eve. Vintage holly and poinsettia design, 10 printable pages, instant PDF download in US Letter and A4."),
    dict(num=90, src='digital/santa_kit/ads/g3_ad_x4.jpg', cover=0.57, listing=4627151772, board='Christmas Gift Ideas',
         kicker='NO CHIMNEY? NO PROBLEM', head="Santa's Magic Key Printable",
         foot="Hang it on the door on Christmas Eve",
         title="Santa's Magic Key Printable for Homes Without a Chimney – Christmas Eve Tag",
         desc="No chimney? Leave Santa's magic key on the door handle on Christmas Eve. A vintage printable key card with a sweet poem, part of our Letter from Santa & Christmas Eve Kit: letter with your child's name, Nice List certificate, envelope, box labels and reindeer food labels."),
    dict(num=91, src='digital/santa_kit/ads/g2_ad_x4.jpg', cover=0.47, listing=4627151772, board='Christmas Gift Ideas',
         kicker='CHRISTMAS EVE TRADITION', head='Magic Reindeer Food Label to Print',
         foot="Oats + red & green sprinkles · print at home",
         title="Magic Reindeer Food Label Printable – Christmas Eve Tradition for Kids",
         desc="Mix oats with red and green sugar sprinkles, fill a jar, add our vintage Magic Reindeer Food label and sprinkle it on the lawn on Christmas Eve. Printable labels with a little poem, part of our 10-page Letter from Santa & Christmas Eve Kit. Instant PDF download."),
    dict(num=92, src='digital/santa_kit/ads/g4_ad_x4.jpg', cover=0.6, listing=4627151772, board='Christmas Gift Ideas',
         kicker='CHRISTMAS EVE BOX', head='Do Not Open Until Christmas Eve',
         foot="Printable box labels with your child's name",
         title="Christmas Eve Box Label Printable – Special Delivery with Your Child's Name",
         desc="Pajamas, a cozy book and hot cocoa in a box, topped with a vintage label: Special Delivery for your child, Do Not Open Until Christmas Eve. Type the name into the PDF and print at home. Part of our Letter from Santa & Christmas Eve Kit, 10 printable pages."),
    dict(num=93, src='digital/santa_kit/ads/g1_ad_x4.jpg', cover=0.55, listing=4627151772, board='Christmas Gift Ideas',
         kicker='CHRISTMAS MORNING SURPRISE', head='Santa Was Here!',
         foot="A thank-you note from Santa for the cookies",
         title="Santa Was Here Note Printable – Thank You for the Cookies, Christmas Morning",
         desc="Leave crumbs, a bitten carrot and a note from Santa: thank you for the yummy cookies and the cold milk! A printable vintage note with your child's name, part of our Letter from Santa & Christmas Eve Kit with Santa's letter, Nice List certificate and more."),
    # 94-97: Mr & Mrs glass heart (28.11). AI scenes (Leonardo) with OUR ornament composited (05_Etsy_Photos/mr_mrs_ads).
    # isAiGenerated; isAiGeneratedPerson for 95 (couple's hands), see mrmrs_batch.json
    dict(num=94, src='05_Etsy_Photos/mr_mrs_ads/m1_tree_etsy_3000x2250.jpg', cover=0.5, listing=4612755942, board='Christmas Gift Ideas',
         kicker='FIRST CHRISTMAS MARRIED', head='Our First Christmas as Mr & Mrs',
         foot='Glass heart ornament · your names + year',
         title='Our First Christmas as Mr and Mrs Ornament 2026 – Personalized Glass Heart',
         desc='Your first Christmas as husband and wife deserves a place on the tree. A glass heart ornament with gold snowflakes, a tuxedo and a wedding dress, your names and the year 2026. A keepsake you will hang every December. Free shipping to the USA and Canada.'),
    dict(num=95, src='05_Etsy_Photos/mr_mrs_ads/m2_hands_etsy_3000x2250.jpg', cover=0.5, listing=4612755942, board='Christmas Gift Ideas',
         kicker='NEWLYWED CHRISTMAS', head='Hang Your First Ornament Together',
         foot='Personalized with both of your names',
         title='First Christmas Married Ornament with Names – Newlywed Couple Gift 2026',
         desc='Start a new tradition: hang your very first ornament together as Mr & Mrs. A personalized glass heart with both of your names and the year, gold snowflake design. A sweet gift for newlyweds, your spouse or the bride and groom. Free shipping to the USA and Canada.'),
    dict(num=96, src='05_Etsy_Photos/mr_mrs_ads/m3_box_etsy_3000x2250.jpg', cover=0.5, listing=4612755942, board='Christmas Gift Ideas',
         kicker='WEDDING GIFT IDEA', head='The Sweetest Gift for the Newlyweds',
         foot='Mr & Mrs heart ornament with their names',
         title='Wedding Christmas Ornament Gift for Newlyweds – Mr and Mrs Glass Heart',
         desc='Looking for a gift for a couple who just got married? A personalized Mr & Mrs glass heart ornament with their names and the year of their first Christmas together. Pretty in a gift box with a red ribbon. Free shipping to the USA and Canada.'),
    dict(num=97, src='05_Etsy_Photos/mr_mrs_ads/m5_album_etsy_3000x2250.jpg', cover=0.5, listing=4612755942, board='Christmas Gift Ideas',
         kicker='WEDDING KEEPSAKE', head='Remember Your First Christmas Together',
         foot='Names + year on a glass heart ornament',
         title='Mr and Mrs Keepsake Ornament – First Christmas Together, Names and Year',
         desc='Next to the wedding album, a little keepsake for your first Christmas as a married couple: a glass heart ornament with your names, the year and gold snowflakes. A thoughtful anniversary, wedding or engagement gift. Free shipping to the USA and Canada.'),
    dict(num=98, src='digital/christmas_games/ads/family1_ad_2000.jpg', listing=4628251389, board='Christmas Gift Ideas',
         kicker='PRINTABLE CHRISTMAS GAMES', head='Family Game Night, Ready for Christmas',
         foot="50 printable games · English + German · print tonight",
         title="Christmas Party Games Printable – 50 Family Games, Trivia, Bingo, Emoji Quiz PDF",
         desc="50 printable Christmas games in one download: trivia, picture bingo with 20 cards, emoji quizzes, word search, mazes, Would You Rather, gift exchange games and more. For kids, teens and adults – perfect for family game night, Christmas Eve and holiday parties. Instant PDF in US Letter and A4, German version included. Lifestyle photo with AI-generated people; the game pages are the real printables."),
    dict(num=99, src='digital/christmas_games/ads/friends1_ad_2000.jpg', listing=4628251389, board='Christmas Gift Ideas',
         kicker='CHRISTMAS PARTY BINGO', head='Picture Bingo for Your Christmas Party',
         foot="20 different cards · calling cards · instant PDF",
         title="Christmas Bingo Printable – 20 Picture Cards for Office, Friends and Family Parties",
         desc="Bring the laughs to your Christmas party: printable picture bingo with 20 different cards and calling cards for the host, plus 49 more party games like trivia, Never Have I Ever, emoji quizzes and a gift exchange dice game. Print at home in minutes. US Letter and A4, German version included. Lifestyle photo with AI-generated people; the bingo cards are the real printables."),
    dict(num=100, src='digital/christmas_games/ads/flatlay1_ad_2000.jpg', listing=4628251389, board='Christmas Gift Ideas',
         kicker='50 GAMES IN ONE PDF', head='Trivia, Emoji Quizzes, Bingo and More',
         foot="For kids, teens & adults · answer keys included",
         title="50 Printable Christmas Games – Trivia, Emoji Quiz, Bingo, Word Search, Party Game Bundle",
         desc="A whole Christmas party in one PDF: 50 printable games with answer keys, score sheet and winner certificates. Christmas trivia, fact or fiction, emoji song quiz, picture bingo, word search, secret code, mazes, picture sudoku, charades cards and gift exchange games. Instant download, print as many as you need for your party. US Letter, A4 and a German version."),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_text(draw, text, path, max_w, max_lines, start, min_size):
    size = start
    while size >= min_size:
        f = font(path, size)
        avg = draw.textlength("abcdefghijklmnopqrstuvwxyz", font=f) / 26
        lines = textwrap.wrap(text, width=max(8, int(max_w / avg)))
        if len(lines) <= max_lines and all(draw.textlength(l, font=f) <= max_w for l in lines):
            return f, lines
        size -= 2
    return font(path, min_size), textwrap.wrap(text, 30)[:max_lines]


def place_photo(canvas, src, cover=None):
    im = Image.open(src).convert("RGB")
    box_w, box_h = W, PHOTO_H
    r = im.width / im.height
    if cover is not None and r > 1:  # wide photo: crop a square, cover = horizontal center (0..1)
        side = im.height
        x = int(min(max(cover * im.width - side / 2, 0), im.width - side))
        im = im.crop((x, 0, x + side, side))
        r = 1
    if abs(r - box_w / box_h) < 0.05:  # square: cover
        im = im.resize((box_w, box_h), Image.LANCZOS)
        canvas.paste(im, (0, HEAD_H))
        return
    # contain on cream, centered
    scale = min(box_w / im.width, box_h / im.height)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    canvas.paste(im, ((box_w - im.width) // 2, HEAD_H + (box_h - im.height) // 2))


def make(pin, idx):
    c = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(c)
    # header
    fk = font(F_BOLD, 26)
    k = pin["kicker"]
    d.text(((W - d.textlength(k, font=fk)) / 2, 38), k, font=fk, fill=TERRA)
    fh, lines = fit_text(d, pin["head"], F_HEAD, W - 110, 2, 74, 50)
    lh = fh.size * 1.18
    y0 = 82 + (HEAD_H - 82 - 20 - lh * len(lines)) / 2
    for i, l in enumerate(lines):
        d.text(((W - d.textlength(l, font=fh)) / 2, y0 + i * lh), l, font=fh, fill=INK)
    place_photo(c, SHOP / pin["src"], pin.get("cover"))
    # footer
    fy = HEAD_H + PHOTO_H
    d.rectangle([0, fy, W, H], fill=GREEN)
    ff, fl = fit_text(d, pin["foot"], F_BODY, W - 100, 1, 38, 28)
    d.text(((W - d.textlength(fl[0], font=ff)) / 2, fy + 34), fl[0], font=ff, fill=CREAM)
    fp = font(F_BOLD, 30)
    pill = "Shop on Etsy  ·  TetaVitaArtPress"
    pw = d.textlength(pill, font=fp) + 70
    px, py = (W - pw) / 2, fy + 108
    d.rounded_rectangle([px, py, px + pw, py + 60], radius=30, fill=TERRA)
    d.text((px + 35, py + 9), pill, font=fp, fill=(255, 255, 255))
    name = f"{idx:02d}_{pin['listing']}.jpg"
    c.save(OUT / name, quality=86, optimize=True, progressive=True)
    return name


def main():
    batch = []
    for i, p in enumerate(PINS, 1):
        name = make(p, p.get("num", i))
        batch.append(dict(file=name, board=p["board"], title=p["title"], description=p["desc"],
                          link=ETSY.format(p["listing"]),
                          image_url=f"https://raw.githubusercontent.com/vitalijgudim-gif/tetavita-pins/main/pins/{name}"))
        assert len(p["title"]) <= 100 and len(p["desc"]) <= 500, name
    (HERE / "batch.json").write_text(json.dumps(batch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(batch), "pins")


if __name__ == "__main__":
    main()
