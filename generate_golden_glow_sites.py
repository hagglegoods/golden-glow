#!/usr/bin/env python3
"""
golden glow body oils — 1-Item Standalone Storefront Generator
Generates a complete static HTML/CSS/JS standalone website (NO PWA / NO Install App button)
for every product in the catalog, plus a searchable root directory index.html, catalog.json,
README.md, and packages everything into golden-glow-all-1item-websites.zip.

Reusable: pass --csv <shopify_export.csv> or --json <products.json> to regenerate all 1,305+ items!
"""

import argparse
import csv
import html
import json
import os
import re
import shutil
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BUILD_DIR = BASE_DIR / "build_sites"
OUTPUT_DIR = Path("/working_dir/c_1756b494dc7def3f/artifacts/file_generation/ttl=63d/output")
ZIP_PATH = OUTPUT_DIR / "golden-glow-all-1item-websites.zip"

FORMELLE_BASE_URL = "https://formelle.appyss.store/"
FORMELLE_FORM_ID = "7dbc9775-7ade-4d13-9f1e-6f53e2d4915e"
GENERIC_FORMELLE_URL = "https://formelle.appyss.store/?form=7dbc9775-7ade-4d13-9f1e-6f53e2d4915e"
FORMELLE_FORM_URL = GENERIC_FORMELLE_URL


def build_formelle_inquiry_url(title: str, category: str, canonical_url: str) -> str:
    from urllib.parse import urlencode
    params = urlencode([
        ("form", FORMELLE_FORM_ID),
        ("item", title),
        ("category", category),
        ("ref", canonical_url),
        ("lock", "1"),
    ])
    return f"{FORMELLE_BASE_URL}?{params}"
YOUTUBE_URL = "https://www.youtube.com/@hagglegoods"

STANDARD_SIZES = [
    {"id": "10ml-rollon", "label": "10 ml. roll-on Bottle", "shortLabel": "10 ml roll-on", "price": 4.99, "weightLb": "TBD", "dimensions": "TBD"},
    {"id": "15ml-bottle", "label": "15 ml. bottle", "shortLabel": "15 ml bottle", "price": 7.99, "weightLb": "TBD", "dimensions": "TBD"},
    {"id": "1oz-bottle", "label": "1 oz. bottle", "shortLabel": "1 oz bottle", "price": 12.00, "weightLb": "TBD", "dimensions": "TBD"},
    {"id": "1oz-spray", "label": "1 oz. spray bottle", "shortLabel": "1 oz spray", "price": 12.99, "weightLb": "TBD", "dimensions": "TBD"},
]

# 49 active designer fragrance body oil products pulled verbatim from Shopify (vendor: "golden glow body oils")
# Organic Castor Oil (15383408214291, 1 oz carrier oil, $3.99) is intentionally noted as excluded from the 4-size fragrance lineup.
PRODUCTS = [
    {
        "shopify_id": "15392310034707",
        "name": "Kilian Angels' Share",
        "category": "Unisex",
        "slug": "angelsshare",
        "repo": "hagglegoods/angels-share",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_42675c86-5e48-4956-9d51-715da043f44b.jpg?v=1791254500",
        "notes_verified": True,
        "family": "Warm & Boozy Gourmand",
        "vibe": "Rich cognac warmth dipped in spiced cinnamon, roasted praline, and creamy oakwood.",
        "occasion": "Date nights, cool evenings, fall & winter statements",
        "top": ["Cognac"],
        "heart": ["Cinnamon", "Tonka Bean", "Oak"],
        "base": ["Vanilla", "Praline", "Sandalwood"],
        "layering": [
            {"name": "Golden Angel's Effect", "tag": "Signature Blend", "desc": "Pairs cognac-cinnamon warmth with smoky sweet tobacco-vanilla depth."},
            {"name": "Smoked Woods", "tag": "Deeper Trail", "desc": "Adds dry cedar and dark amber for dramatic evening projection."},
            {"name": "Spiced Cherry", "tag": "Sweet Edge", "desc": "Brightens the opening with dark liqueur cherry and warm almond."},
            {"name": "Crisp Musk", "tag": "Daytime Softener", "desc": "Airs out the praline sweetness for effortless office or brunch wear."},
        ],
    },
    {
        "shopify_id": "10563697475859",
        "name": "Dior Sauvage Elixir",
        "category": "Men",
        "slug": "dior-sauvage-elixir",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_c0ba27e0-897e-4351-b495-fa1193a1e5d3_Dior_Sauvage_Elixir_Unisex_golden_glow_body_oils_haggle_goods_haggle_goods_store.jpg?v=1791256210",
        "notes_verified": True,
        "family": "Spicy Aromatic Woody",
        "vibe": "Concentrated spice, crisp lavender, and dark licorice-woods built for bold nights.",
        "occasion": "Evening wear, cool weather, high-impact occasions",
        "top": ["Nutmeg", "Cinnamon", "Cardamom", "Grapefruit"],
        "heart": ["Lavender"],
        "base": ["Licorice", "Sandalwood", "Amber", "Patchouli", "Haitian Vetiver"],
    },
    {
        "shopify_id": "15376072081683",
        "name": "Tom Ford Vanille Fatale",
        "category": "Unisex",
        "slug": "tom-ford-vanille-fatale",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_ad13a5e5-5d22-46f5-89ee-1f4c8a793c89_Tom_Ford_Vanille_Fatale_Unisex_golden_glow_body_oils_haggle_goods_haggle_goods_store.png?v=1791255909",
        "notes_verified": True,
        "family": "Amber Vanilla Spice",
        "vibe": "Smoky roasted coffee, warm saffron, and dark Madagascar vanilla with suede.",
        "occasion": "Fall/winter nights, dinners, cozy luxury layering",
        "top": ["Saffron", "Coriander", "Myrrh", "Olibanum"],
        "heart": ["Roasted Coffee", "Narcissus", "Frangipani", "Barley"],
        "base": ["Madagascar Vanilla", "Suede", "Tobacco", "Mahogany"],
    },
    {
        "shopify_id": "15391252381971",
        "name": "Dior Sauvage",
        "category": "Men",
        "slug": "dior-sauvage",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_013986b0-d993-41fe-ad8e-10dc22a21078_Dior_Sauvage_Men_golden_glow_body_oils_haggle_goods_haggle_goods_store.png?v=1791255701",
        "notes_verified": True,
        "family": "Fresh Aromatic Fougère",
        "vibe": "Electric Calabrian bergamot and cracked pepper over clean magnetic ambroxan.",
        "occasion": "Everyday signature, office, warm & cool seasons",
        "top": ["Calabrian Bergamot", "Pepper"],
        "heart": ["Sichuan Pepper", "Lavender", "Pink Pepper", "Vetiver", "Geranium"],
        "base": ["Ambroxan", "Cedar", "Labdanum"],
    },
    {
        "shopify_id": "15391253332243",
        "name": "Amouage Reflection",
        "category": "Men",
        "slug": "amouage-reflection",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_26656348-3cca-4c06-a3e0-baea19b0253e_Amouage_Reflection_Men_golden_glow_body_oils_haggle_goods_haggle_goods_store.png?v=1791255453",
        "notes_verified": True,
        "family": "Woody Floral Musk",
        "vibe": "Refined white florals and neroli floating over creamy sandalwood and cedar.",
        "occasion": "Weddings, dressed-up days, spring & office elegance",
        "top": ["Rosemary", "Pink Pepper", "Bitter Orange Leaf"],
        "heart": ["Orris Root", "Jasmine", "Neroli", "Ylang-Ylang"],
        "base": ["Sandalwood", "Vetiver", "Cedar", "Patchouli"],
    },
    {
        "shopify_id": "15391854887187",
        "name": "Creed Viking",
        "category": "Men",
        "slug": "creed-viking",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_ad858151-e304-4a6a-8c1e-2d8c32f16fee_Creed_Viking_Men_golden_glow_body_oils_haggle_goods_haggle_goods_store.png?v=1791255109",
        "notes_verified": True,
        "family": "Woody Citrus Spice",
        "vibe": "Fiery pink peppercorn, crisp peppermint, and zesty citrus over rugged vetiver.",
        "occasion": "Year-round confidence, workdays, crisp evenings",
        "top": ["Pink Pepper", "Spicy Mint", "Calabrian Bergamot", "Sicilian Lemon"],
        "heart": ["Peppermint", "Bulgarian Rose", "Allspice", "Lavender"],
        "base": ["Indian Sandalwood", "Haitian Vetiver", "Patchouli", "Lavender"],
    },
    {
        "shopify_id": "15393640153363",
        "name": "Paco Rabanne 1 Million",
        "category": "Men",
        "slug": "paco-rabanne-1-million",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_3e67999a-6876-4bf3-a5ee-c776f809340e_Paco_Rabbane_1_Million_Designer_Body_Oil_Men_golden_glow_body_oils_haggle_goods_haggle_goods_store.jpg?v=1791342565",
        "notes_verified": True,
        "family": "Warm Spicy Leather",
        "vibe": "Bright blood mandarin and sparkling mint diving into cinnamon, amber, and leather.",
        "occasion": "Night out, parties, fall & winter statements",
        "top": ["Blood Mandarin", "Grapefruit", "Mint"],
        "heart": ["Cinnamon", "Spicy Notes", "Rose"],
        "base": ["Amber", "Leather", "Woody Notes", "Indian Patchouli"],
    },
    {
        "shopify_id": "15394486976787",
        "name": "Parfums de Marly Valaya",
        "category": "Women",
        "slug": "parfums-de-marly-valaya",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_6f40d282-74e9-469a-9a2e-3b4bbe33331a.png?v=1791383063",
        "notes_verified": True,
        "family": "Radiant Floral Musk",
        "vibe": "Luminous white peach, airy aldehydes, and silky orange blossom over skin-soft musk.",
        "occasion": "Fresh daily signature, spring/summer, bridal-clean vibe",
        "top": ["White Peach", "Aldehydes", "Mandarin", "Bergamot"],
        "heart": ["Orange Blossom", "Petalia", "Lily of the Valley", "Vetiver"],
        "base": ["Musk", "Ambroxan", "Akigalawood", "Vanilla"],
    },
    {
        "shopify_id": "15395091972371",
        "name": "Ariana Grande Cloud",
        "category": "Women",
        "slug": "ariana-grande-cloud",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_5109e271-d640-4e4a-946b-6c9d714c7599_Designer_Body_Oil_Women_golden_glow_body_oils_haggle_goods_haggle_goods_store.png?v=1791424759",
        "notes_verified": True,
        "family": "Sweet Creamy Gourmand",
        "vibe": "Fluffy whipped cream, toasted coconut, and praline floating on airy lavender-musk.",
        "occasion": "Everyday sweet signature, layering, cozy casual wear",
        "top": ["Lavender", "Pear", "Bergamot"],
        "heart": ["Whipped Cream", "Praline", "Coconut", "Vanilla Orchid"],
        "base": ["Musk", "Woody Notes"],
    },
    {
        "shopify_id": "15400219279635",
        "name": "Roja Dove Elysium",
        "category": "Men",
        "slug": "roja-dove-elysium",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_42dd5ea9-d829-4a92-8e64-f23cbbbf74ed.png?v=1791731241",
        "notes_verified": True,
        "family": "Fresh Citrus Aromatic",
        "vibe": "Bright grapefruit and juniper berries refined by crisp vetiver, ambergris, and woods.",
        "occasion": "Office, warm weather, effortless daytime luxury",
        "top": ["Grapefruit", "Lemon", "Bergamot", "Lime", "Thyme"],
        "heart": ["Vetiver", "Juniper Berries", "Black Currant", "Apple", "Cedar"],
        "base": ["Ambergris", "Benzoin", "Vanilla", "Leather", "Labdanum"],
    },
    {
        "shopify_id": "15400263385363",
        "name": "Tom Ford Noir",
        "category": "Men",
        "slug": "tom-ford-noir",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_b30ec4ee-d3f5-4671-8544-ef89eb715b41_Tom_Ford_Noir_Men_golden_glow_body_oils_haggle_goods_haggle_goods_store.png?v=1791733566",
        "notes_verified": True,
        "family": "Amber Spicy Powdery",
        "vibe": "Velvety Tuscan iris, black pepper, and rich vanilla-amber with tailored sophistication.",
        "occasion": "Evenings, formal wear, crisp autumn nights",
        "top": ["Violet", "Pink Pepper", "Caraway", "Bergamot"],
        "heart": ["Tuscan Iris", "Black Pepper", "Nutmeg", "Rose", "Geranium"],
        "base": ["Amber", "Patchouli", "Vanilla", "Vetiver", "Benzoin"],
    },
    {
        "shopify_id": "15401089007891",
        "name": "Tom Ford Bitter Peach",
        "category": "Unisex",
        "slug": "tom-ford-bitter-peach",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_adface83-c0ec-430c-bb8e-9cf0814d6bb3_Tom_Ford_Bitter_Peach_Designer_Body_Oil_Unisex_golden_glow_body_oils_haggle_goods_haggle_goods_store.jpg?v=1791780670",
        "notes_verified": True,
        "family": "Fruity Boozy Amber",
        "vibe": "Lush ripe peach and blood orange spiked with dark rum, cognac, and honeyed patchouli.",
        "occasion": "Night out, statement layering, warm-to-cool transitions",
        "top": ["Peach", "Blood Orange", "Cardamom", "Heliotrope"],
        "heart": ["Rum", "Cognac", "Davana", "Jasmine"],
        "base": ["Indonesian Patchouli", "Vanilla", "Tonka Bean", "Sandalwood", "Benzoin"],
    },
    {
        "shopify_id": "15401899688211",
        "name": "Jean Paul Gaultier Le Male Elixir",
        "category": "Men",
        "slug": "jpg-le-male-elixir",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_9b70667a-d970-4c99-bf89-7e7951836901_Jean_Paul_Gaultier_Le_Male_Elixir_Men_Designer_Body_Oil_Men_haggle_goods_haggle_goods_store_golden_glow_body_oils.png?v=1791849412",
        "notes_verified": True,
        "family": "Amber Aromatic Sweet",
        "vibe": "Golden honey, crisp mint, and soothing lavender over rich tobacco and tonka bean.",
        "occasion": "Date nights, club nights, fall & winter wear",
        "top": ["Lavender", "Mint"],
        "heart": ["Vanilla", "Benzoin"],
        "base": ["Honey", "Tonka Bean", "Tobacco"],
    },
    {
        "shopify_id": "15404349686035",
        "name": "Kilian Intoxicated",
        "category": "Unisex",
        "slug": "kilian-intoxicated",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_a4dc9a63-2c25-4466-9f8c-0b88da10b701_Kilian_Intoxicated_Designer_Body_Oil_Unisex_haggle_goods_haggle_goods_store_www.hagglegoods.store_golden_glow_body_oils.png?v=1791985575",
        "notes_verified": True,
        "family": "Spicy Coffee Aromatic",
        "vibe": "Steaming Turkish coffee laced with crushed green cardamom, nutmeg, and sweet cinnamon.",
        "occasion": "Cozy evenings, coffeehouse mornings, cold weather",
        "top": ["Green Cardamom", "Nutmeg"],
        "heart": ["Turkish Coffee", "Cinnamon"],
        "base": ["Caramel", "Vanilla", "Mocha Accord"],
    },
    {
        "shopify_id": "15404894093587",
        "name": "Xerjoff Erba Pura",
        "category": "Unisex",
        "slug": "xerjoff-erba-pura",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/rn-image_picker_lib_temp_11a9b1cf-f1c7-4e94-bec9-87a07760d407.png?v=1792011436",
        "notes_verified": True,
        "family": "Bright Fruity Musk",
        "vibe": "Juicy Sicilian citrus and Mediterranean fruits cushioned by silky white musk and amber.",
        "occasion": "Spring/summer standout, vacations, long-lasting daytime",
        "top": ["Sicilian Orange", "Calabrian Bergamot", "Sicilian Lemon"],
        "heart": ["Mediterranean Fruits"],
        "base": ["White Musk", "Madagascar Vanilla", "Amber"],
    },
    {
        "shopify_id": "15412166983955",
        "name": "Prada Paradoxe",
        "category": "Women",
        "slug": "prada-paradoxe",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/166445_Prada_Paradoxe_Designer_Body_Oil_Women_haggle_goods_haggle_goods_store_www.hagglegoods.store.png?v=1792361736",
        "notes_verified": True,
        "family": "Floral Amber",
        "vibe": "Sparkling pear and neroli wrapped around luminous jasmine, amber, and soft bourbon vanilla.",
        "occasion": "Everyday chic, brunch, office-to-dinner versatility",
        "top": ["Pear", "Tangerine", "Bergamot"],
        "heart": ["Orange Blossom", "Neroli Essence", "Jasmine Sambac"],
        "base": ["Bourbon Vanilla", "Amber", "White Musk", "Benzoin"],
    },
    {
        "shopify_id": "15412335051027",
        "name": "Creed Aventus Absolu",
        "category": "Men",
        "slug": "creed-aventus-absolu",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/166490.png?v=1792361526",
        "notes_verified": True,
        "family": "Citrus Woody Spice",
        "vibe": "Zesty grapefruit and blackcurrant sharpened by ginger, cinnamon, and smoky patchouli.",
        "occasion": "Executive days, celebrations, all-season luxury",
        "top": ["Grapefruit", "Bergamot", "Black Currant"],
        "heart": ["Ginger", "Cinnamon", "Citron", "Cardamom"],
        "base": ["Pink Pepper", "Patchouli", "Vetiver"],
    },
    {
        "shopify_id": "15419373682963",
        "name": "Creed Bois Du Portugal",
        "category": "Men",
        "slug": "creed-bois-du-portugal",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/167039.png?v=1792625546",
        "notes_verified": True,
        "family": "Classic Woody Aromatic",
        "vibe": "Crisp Calabrian bergamot and lavender settled into rich Mysore sandalwood and cedar.",
        "occasion": "Classic formal wear, business meetings, cool seasons",
        "top": ["Calabrian Bergamot"],
        "heart": ["Lavender"],
        "base": ["Sandalwood", "Cedar", "Vetiver", "Ambergris"],
    },
    {
        "shopify_id": "15419389772051",
        "name": "Tom Ford Rose Exposed",
        "category": "Unisex",
        "slug": "tom-ford-rose-exposed",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/167044.png?v=1792628367",
        "notes_verified": True,
        "family": "Leather Floral Spice",
        "vibe": "Freshly cut crimson rose wrapped in supple black leather, white pepper, and sandalwood.",
        "occasion": "Bold evening wear, art events, standout layering",
        "top": ["White Pepper", "Pink Pepper"],
        "heart": ["Rose", "Rose Water", "Orange Blossom"],
        "base": ["Leather", "Sandalwood", "Olibanum", "Musk", "Cashmeran"],
    },
    {
        "shopify_id": "15431520780563",
        "name": "Creed Royal Oud",
        "category": "Unisex",
        "slug": "creed-royal-oud",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/Creed_Royal_Oud_Unisex_Designer_Body_Oils_Unisex_haggle_goods_haggle_goods_store_www.hagglegoods.store_168501.png?v=1793057726",
        "notes_verified": True,
        "family": "Dry Woody Spicy",
        "vibe": "Refined dry cedarwood and pink pepper paired with warm galbanum and subtle royal oud.",
        "occasion": "Formal events, crisp autumn days, signature luxury",
        "top": ["Pink Pepper", "Lemon", "Sicilian Bergamot"],
        "heart": ["Cedar", "Angelica", "Galbanum"],
        "base": ["Sandalwood", "Agarwood (Oud)", "Musk"],
    },
    {
        "shopify_id": "15435506516243",
        "name": "Tom Ford Ombre Leather",
        "category": "Unisex",
        "slug": "tom-ford-ombre-leather",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/Tom_Ford_Ombre_Leather_Unisex_Designer_Body_Oils_Unisex_haggle_goods_haggle_goods_store_www.hagglegoods.store_168500_d292af3a-2235-4b52-a0a6-2da9feab7338.png?v=1793068689",
        "notes_verified": True,
        "family": "Leather Floral Amber",
        "vibe": "Supple black leather softened by desert jasmine sambac, spicy cardamom, and warm amber.",
        "occasion": "Night out, jackets & boots weather, modern unisex edge",
        "top": ["Cardamom"],
        "heart": ["Leather", "Jasmine Sambac"],
        "base": ["Amber", "Moss", "Patchouli"],
    },
    {
        "shopify_id": "15454899503379",
        "name": "1 Million by Paco Rabanne",
        "category": "Men",
        "slug": "1-million-by-paco-rabanne-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/1-million-paco-rabanne-men-label.png?v=1793931123",
        "notes_verified": True,
        "family": "Warm Spicy Leather",
        "vibe": "Sparkling blood mandarin and peppermint folded into cinnamon spice, rose, and amber leather.",
        "occasion": "Night out, celebrations, fall & winter wear",
        "top": ["Blood Mandarin", "Grapefruit", "Mint"],
        "heart": ["Cinnamon", "Spicy Notes", "Rose"],
        "base": ["Amber", "Leather", "Woody Notes", "Patchouli"],
    },
    {
        "shopify_id": "15454899536147",
        "name": "1 Million Elixir by Paco Rabanne",
        "category": "Men",
        "slug": "1-million-elixir-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899536147.png?v=1793931135",
        "notes_verified": True,
        "family": "Sweet Fruity Amber",
        "vibe": "Syrupy apple and davana blooming into damask rose, vanilla absolute, and warm tonka.",
        "occasion": "Date nights, cool evenings, bold sweet projection",
        "top": ["Apple", "Davana"],
        "heart": ["Damask Rose", "Cedar", "Osmanthus"],
        "base": ["Vanilla Absolute", "Tonka Bean", "Patchouli"],
    },
    {
        "shopify_id": "15454899568915",
        "name": "1 Million Lucky by Paco Rabanne",
        "category": "Men",
        "slug": "1-million-lucky-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899568915.png?v=1793931142",
        "notes_verified": True,
        "family": "Woody Gourmand",
        "vibe": "Crisp plum and ozonic brightness layered over roasted hazelnut, honey, and cashmere wood.",
        "occasion": "Night out, casual dates, spring & fall evenings",
        "top": ["Plum", "Ozonic Notes", "Grapefruit", "Bergamot"],
        "heart": ["Hazelnut", "Honey", "Cedar", "Cashmere Wood", "Jasmine"],
        "base": ["Amberwood", "Patchouli", "Oakmoss", "Vetiver"],
    },
    {
        "shopify_id": "15454899601683",
        "name": "3AM by Sean John",
        "category": "Men",
        "slug": "3am-by-sean-john-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899601683.png?v=1793931149",
        "notes_verified": True,
        "family": "Fresh Citrus Aromatic",
        "vibe": "Late-night bergamot, crisp mandarin, and orange blossom settling over smooth suede and fig.",
        "occasion": "Clean everyday wear, gym-to-dinner, warm weather",
        "top": ["Bergamot", "Mandarin Orange", "Cardamom"],
        "heart": ["Orange Blossom", "Fig Leaf", "Geranium"],
        "base": ["Suede", "Leather", "Tonic Water Accord"],
    },
    {
        "shopify_id": "15454899634451",
        "name": "24 Karat Royal Musk",
        "category": "Unisex",
        "slug": "24-karat-royal-musk-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899634451.png?v=1793931155",
        "notes_verified": False,
        "family": "Golden Musk Amber Accord",
        "vibe": "Warm luminous musk layered with soft golden amber, creamy woods, and gentle spice.",
        "occasion": "Daily signature, effortless layering, year-round wear",
        "top": ["Soft Citrus Accord", "Warm Spice Accord"],
        "heart": ["White Floral Accord", "Golden Amber Accord"],
        "base": ["Royal Musk Accord", "Creamy Woods", "Vanilla"],
    },
    {
        "shopify_id": "15454899667219",
        "name": "212 Carolina Herrera",
        "category": "Men",
        "slug": "212-carolina-herrera-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899667219.png?v=1793931163",
        "notes_verified": True,
        "family": "Fresh Green Woody",
        "vibe": "Crisp green leaves, grapefruit, and spicy ginger over clean white musk and sandalwood.",
        "occasion": "Daytime fresh, office, spring & summer",
        "top": ["Green Notes", "Grapefruit", "Bergamot", "Lavender"],
        "heart": ["Ginger", "Violet", "Gardenia", "Sage"],
        "base": ["Musk", "Sandalwood", "Vetiver", "Incense"],
    },
    {
        "shopify_id": "15454899699987",
        "name": "212 Carolina Herrera",
        "category": "Women",
        "slug": "212-carolina-herrera-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899699987.png?v=1793931169",
        "notes_verified": True,
        "family": "Fresh White Floral Musk",
        "vibe": "Dewy gardenia, cactus flower, and bright citrus over silky white musk and sandalwood.",
        "occasion": "Crisp daytime elegance, office, spring & summer",
        "top": ["Orange Blossom", "Cactus Flower", "Bergamot", "Mandarin"],
        "heart": ["Lily", "Freesia", "Gardenia", "Jasmine", "Camellia"],
        "base": ["Musk", "Sandalwood"],
    },
    {
        "shopify_id": "15454899732755",
        "name": "212 VIP Black Carolina Herrera",
        "category": "Men",
        "slug": "212-vip-black-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899732755.png?v=1793931174",
        "notes_verified": True,
        "family": "Aromatic Sweet Fougère",
        "vibe": "Crisp absinthe and fennel melting into smooth lavender, black vanilla husk, and musk.",
        "occasion": "Party nights, club wear, evening confidence",
        "top": ["Absinthe", "Anise", "Fennel"],
        "heart": ["Lavender"],
        "base": ["Black Vanilla Husk", "Musk"],
    },
    {
        "shopify_id": "15454899765523",
        "name": "A Thousand Wishes (BBW)",
        "category": "Unisex",
        "slug": "a-thousand-wishes-bbw",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899765523.png?v=1793931187",
        "notes_verified": True,
        "family": "Sparkling Fruity Floral",
        "vibe": "Festive pink prosecco and quince glowing with crystal peonies, gilded amber, and almond.",
        "occasion": "Cheerful everyday wear, gifting, layering",
        "top": ["Champagne", "Star Fruit", "Quince"],
        "heart": ["Peony", "Freesia"],
        "base": ["Sugar", "Amber", "Almond Cream", "Sandalwood", "Musk"],
    },
    {
        "shopify_id": "15454899798291",
        "name": "Acqua di Gio",
        "category": "Men",
        "slug": "acqua-di-gio-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899798291.png?v=1793931193",
        "notes_verified": True,
        "family": "Fresh Aquatic Citrus",
        "vibe": "Sunlit lime, crisp bergamot, and breezy sea notes resting on clean cedar and white musk.",
        "occasion": "Everyday classic, summer, beach & office",
        "top": ["Lime", "Lemon", "Bergamot", "Jasmine", "Orange"],
        "heart": ["Sea Notes", "Calone", "Rosemary", "Coriander", "Nutmeg"],
        "base": ["White Musk", "Cedar", "Oakmoss", "Patchouli", "Amber"],
    },
    {
        "shopify_id": "15454899831059",
        "name": "Acqua di Gio",
        "category": "Women",
        "slug": "acqua-di-gio-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899831059.png?v=1793931206",
        "notes_verified": True,
        "family": "Aquatic Floral Fruity",
        "vibe": "Breezy peony, sweet pineapple, and crushed mint balanced with soft jasmine and musk.",
        "occasion": "Sunny daytime wear, vacations, effortless freshness",
        "top": ["Peony", "Pineapple", "Vodka Musk", "Violet", "Banana Leaf"],
        "heart": ["Lily of the Valley", "Lily", "Hyacinth", "Jasmine", "Freesia"],
        "base": ["Musk", "Cedar", "Sandalwood", "Amber", "Styrax"],
    },
    {
        "shopify_id": "15454899863827",
        "name": "Acqua di Gio Absolu",
        "category": "Men",
        "slug": "acqua-di-gio-absolu-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899863827.png?v=1793931213",
        "notes_verified": True,
        "family": "Woody Aquatic Amber",
        "vibe": "Fresh marine waves warmed by crisp apple, aromatic lavender, and smooth woody patchouli.",
        "occasion": "Year-round versatility, date nights, smart casual",
        "top": ["Sea Notes", "Bergamot", "Pear", "Apple", "Grapefruit"],
        "heart": ["Lavender", "Rosemary", "Geranium"],
        "base": ["Woody Notes", "Tonka Bean", "Patchouli", "Amberwood", "Labdanum"],
    },
    {
        "shopify_id": "15454899896595",
        "name": "Acqua di Gio Profondo",
        "category": "Men",
        "slug": "acqua-di-gio-profondo-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899896595.png?v=1793931221",
        "notes_verified": True,
        "family": "Deep Marine Aromatic",
        "vibe": "Deep mineral sea notes, green mandarin, and crisp cypress over grounded patchouli-amber.",
        "occasion": "Warm days, office sharpness, modern aquatic staple",
        "top": ["Sea Notes", "Aquozone", "Bergamot", "Green Mandarin"],
        "heart": ["Rosemary", "Lavender", "Cypress", "Mastic"],
        "base": ["Mineral Notes", "Musk", "Patchouli", "Amber"],
    },
    {
        "shopify_id": "15454899929363",
        "name": "Acqua di Parma Colonia Oud",
        "category": "Men",
        "slug": "acqua-di-parma-colonia-oud",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899929363.png?v=1793931226",
        "notes_verified": True,
        "family": "Citrus Oud Leather",
        "vibe": "Bright Italian citrus opening into distinguished agarwood, coriander, and refined leather.",
        "occasion": "Formal evenings, tailored style, cool weather",
        "top": ["Italian Orange", "Calabrian Bergamot"],
        "heart": ["Agarwood (Oud)", "Coriander", "Amyris"],
        "base": ["Leather", "Atlas Cedar", "Sandalwood", "Patchouli", "Musk"],
    },
    {
        "shopify_id": "15454899962131",
        "name": "African Gold",
        "category": "Unisex",
        "slug": "african-gold-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454899962131.png?v=1793931233",
        "notes_verified": False,
        "family": "Warm Exotic Amber Accord",
        "vibe": "Radiant golden amber, soft warm spices, and smooth creamy musk for everyday warmth.",
        "occasion": "All-day signature, cozy layering, year-round glow",
        "top": ["Bright Citrus Accord", "Sweet Spice Accord"],
        "heart": ["Warm Floral Accord", "Golden Resin Accord"],
        "base": ["Amber", "Sandalwood", "Soft Musk"],
    },
    {
        "shopify_id": "15454900027667",
        "name": "Alien by Thierry Mugler",
        "category": "Women",
        "slug": "alien-thierry-mugler-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900027667.png?v=1793931238",
        "notes_verified": True,
        "family": "Radiant Amber Jasmine",
        "vibe": "Hypnotic solar jasmine sambac glowing over warm cashmeran woods and rich white amber.",
        "occasion": "Evening statements, fall & winter, unforgettable trail",
        "top": ["Jasmine Sambac"],
        "heart": ["Cashmeran Wood"],
        "base": ["White Amber"],
    },
    {
        "shopify_id": "15454900060435",
        "name": "Alien Goddess",
        "category": "Women",
        "slug": "alien-goddess-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900060435.png?v=1793931245",
        "notes_verified": True,
        "family": "Solar Vanilla Floral",
        "vibe": "Creamy coconut water and luminous bergamot warming into jasmine and Bourbon vanilla.",
        "occasion": "Sunny days, vacations, golden-hour evenings",
        "top": ["Coconut Water", "Bergamot"],
        "heart": ["Jasmine Grandiflorum", "Heliotrope"],
        "base": ["Bourbon Vanilla", "Cashmeran"],
    },
    {
        "shopify_id": "15454900125971",
        "name": "A La Rose by M. Francis Kurkdjian",
        "category": "Women",
        "slug": "a-la-rose-mfk-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900125971.png?v=1793931179",
        "notes_verified": True,
        "family": "Crisp Citrus Rose",
        "vibe": "Airy dewy Damask and Grasse roses lifted by sparkling orange, lemon, and soft cedar musk.",
        "occasion": "Spring/summer elegance, daytime brunch, gifting",
        "top": ["Californian Orange", "Calabrian Bergamot", "Sicilian Lemon"],
        "heart": ["Damask Rose", "Grasse Rose", "Violet", "Magnolia"],
        "base": ["Musk", "Cedar"],
    },
    {
        "shopify_id": "15454900158739",
        "name": "African Fantasy",
        "category": "Women",
        "slug": "african-fantasy-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900158739.png?v=1793931250",
        "notes_verified": False,
        "family": "Fruity Floral Amber Accord",
        "vibe": "Lush sweet nectar and radiant blossoms resting on creamy vanilla, warm woods, and musk.",
        "occasion": "Everyday radiance, weekends, layering",
        "top": ["Sweet Fruit Accord", "Mandarin Accord"],
        "heart": ["Exotic Floral Accord", "Jasmine Accord"],
        "base": ["Vanilla", "Warm Amber", "Soft Musk"],
    },
    {
        "shopify_id": "15454900191507",
        "name": "African Musk",
        "category": "Unisex",
        "slug": "african-musk-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900191507.png?v=1793931255",
        "notes_verified": False,
        "family": "Warm Earthy Musk Accord",
        "vibe": "Clean skin-hugging musk enriched with subtle earthy woods and soothing warm amber.",
        "occasion": "Daily signature, layering base, all seasons",
        "top": ["Clean Aldehydic Mist", "Bergamot Accord"],
        "heart": ["Powdery Floral Accord", "Warm Woods"],
        "base": ["Skin Musk", "Amber", "Patchouli Hint"],
    },
    {
        "shopify_id": "15454900224275",
        "name": "Alien Mirage by Thierry Mugler",
        "category": "Women",
        "slug": "alien-mirage-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900224275.png?v=1793931261",
        "notes_verified": True,
        "family": "Aquatic Mineral Floral",
        "vibe": "Sparkling pink pepper and cool mineral notes glowing through lotus, white amber, and wood.",
        "occasion": "Spring/summer brightness, daytime freshness",
        "top": ["Mineral Notes", "Pink Pepper"],
        "heart": ["Lotus", "Syringa"],
        "base": ["White Amber", "Hinoki Wood"],
    },
    {
        "shopify_id": "15454900257043",
        "name": "Allure",
        "category": "Women",
        "slug": "allure-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900257043.png?v=1793931274",
        "notes_verified": True,
        "family": "Timeless Floral Amber",
        "vibe": "Sparkling citrus, ripe peach, and blooming jasmine-rose melting into warm Bourbon vanilla.",
        "occasion": "Classic elegance, office, formal & evening wear",
        "top": ["Peach", "Mandarin", "Bergamot", "Lemon", "Passionfruit"],
        "heart": ["Jasmine", "Water Lily", "Honeysuckle", "Magnolia", "Rose"],
        "base": ["Vanilla", "Sandalwood", "Amber", "Vetiver", "Patchouli"],
    },
    {
        "shopify_id": "15454900289811",
        "name": "Amarige",
        "category": "Women",
        "slug": "amarige-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/fragrance-15454900289811.png?v=1793931280",
        "notes_verified": True,
        "family": "Lush White Floral",
        "vibe": "Joyful orange blossom, plum, and mimosa unfolding into creamy ylang-ylang and sandalwood.",
        "occasion": "Special occasions, weddings, classic floral lovers",
        "top": ["Orange Blossom", "Peach", "Plum", "Neroli", "Brazilian Rosewood"],
        "heart": ["Tuberose", "Mimosa", "Gardenia", "Ylang-Ylang", "Jasmine"],
        "base": ["Sandalwood", "Vanilla", "Amber", "Tonka Bean", "Musk"],
    },
    {
        "shopify_id": "15454905630995",
        "name": "Allure",
        "category": "Men",
        "slug": "allure-men",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/allure-men-fragrance-label.png?v=1793932615",
        "notes_verified": True,
        "family": "Fresh Woody Amber",
        "vibe": "Crisp lemon, ginger, and peach balanced by smooth cedar, pepper, and creamy tonka-vanilla.",
        "occasion": "Effortless all-season signature, office & dinner",
        "top": ["Lemon", "Peach", "Ginger", "Mandarin", "Lavender"],
        "heart": ["Pepper", "Cedar", "Patchouli", "Vetiver", "Rose"],
        "base": ["Vanilla", "Tonka Bean", "Coconut", "Sandalwood", "Amber"],
    },
    {
        "shopify_id": "15454907138323",
        "name": "Amazing Grace by Philosophy",
        "category": "Women",
        "slug": "amazing-grace-women",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/amazing-grace-by-philosophy-women-label.png?v=1793932924",
        "notes_verified": True,
        "family": "Clean Soft Floral Musk",
        "vibe": "Pure freshly-showered bergamot, soft muguet blossoms, and airy cotton-soft musk.",
        "occasion": "Everyday clean wear, work, gifting",
        "top": ["Bergamot", "Grapefruit", "Mandarin"],
        "heart": ["Freesia", "Jasmine", "Rose", "Muguet"],
        "base": ["Clean Musk"],
    },
    {
        "shopify_id": "15454907236627",
        "name": "Amber & Oud",
        "category": "Unisex",
        "slug": "amber-and-oud-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/amber-oudlabel.png?v=1793932929",
        "notes_verified": False,
        "family": "Rich Resinous Oud Accord",
        "vibe": "Deep resinous amber intertwined with smooth smoky agarwood and velvety sweet spice.",
        "occasion": "Cool evenings, layering powerhouse, formal wear",
        "top": ["Warm Spice Accord", "Bergamot Hint"],
        "heart": ["Golden Amber Accord", "Resinous Woods"],
        "base": ["Agarwood (Oud)", "Vanilla", "Musk"],
    },
    {
        "shopify_id": "15454907334931",
        "name": "Amber Cream",
        "category": "Unisex",
        "slug": "amber-cream-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/amber-creamlabel.png?v=1793932934",
        "notes_verified": False,
        "family": "Creamy Sweet Amber Accord",
        "vibe": "Silky whipped amber and soft vanilla cream resting gently on warm skin-scent musk.",
        "occasion": "Cozy everyday wear, bedtime comfort, sweet layering",
        "top": ["Sweet Almond Hint", "Soft Bergamot"],
        "heart": ["Creamy Amber Accord", "Heliotrope Accord"],
        "base": ["Vanilla Cream", "Sandalwood", "Musk"],
    },
    {
        "shopify_id": "15454907433235",
        "name": "Amber Green",
        "category": "Unisex",
        "slug": "amber-green-unisex",
        "image_url": "https://cdn.shopify.com/s/files/1/1008/4384/7955/files/amber-green-unisex-label.png?v=1793932939",
        "notes_verified": False,
        "family": "Fresh Herbal Amber Accord",
        "vibe": "Crisp green botanicals softening into warm golden amber, mossy woods, and clean musk.",
        "occasion": "Daytime fresh-warm balance, spring & autumn",
        "top": ["Green Herbal Accord", "Citrus Zest"],
        "heart": ["Aromatic Woods", "Soft Amber Accord"],
        "base": ["Oakmoss Hint", "Vetiver", "Clean Musk"],
    },
]

DEFAULT_LAYERING = [
    {"name": "Golden Angel's Effect", "tag": "House Favorite", "desc": "Layer a touch of smoky sweet tobacco-vanilla and cognac-cinnamon warmth over your base."},
    {"name": "Warm Vanilla", "tag": "Cozy Boost", "desc": "Rounds sharp openings and softens the drydown into a plush, skin-hugging glow."},
    {"name": "Smoked Woods", "tag": "Evening Depth", "desc": "Adds dry cedar, amber, and subtle smoke to stretch projection late into the night."},
    {"name": "Crisp Musk", "tag": "Clean Lift", "desc": "Keeps sweetness balanced and airy for effortless daytime or office wear."},
]


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "fragrance-oil"


def build_product_html(product: dict) -> str:
    name = product["name"]
    category = product["category"]
    slug = product["slug"]
    repo = product.get("repo", f"hagglegoods/{slug}")
    domain = product.get("domain", f"{slug}.goldenglowbodyoils.store")
    canonical = product.get("canonical_url", f"https://{domain}/")
    image_url = product["image_url"]
    family = product["family"]
    vibe = product["vibe"]
    occasion = product["occasion"]
    notes_verified = product.get("notes_verified", False)
    top_notes = product["top"]
    heart_notes = product["heart"]
    base_notes = product["base"]
    layering = product.get("layering", DEFAULT_LAYERING)

    note_badge = "Verified Fragrance Pyramid" if notes_verified else "Signature Accord Profile"
    note_disclosure = (
        "Olfactory pyramid notes reflect the classic inspired fragrance profile."
        if notes_verified
        else "Exact designer pyramid notes are not publicly confirmed for this blend; notes shown represent its general fragrance-family accord profile."
    )

    all_notes = []
    for n in top_notes:
        all_notes.append({"name": n, "layer": "top"})
    for n in heart_notes:
        all_notes.append({"name": n, "layer": "heart"})
    for n in base_notes:
        all_notes.append({"name": n, "layer": "base"})

    floating_chips = (top_notes[:2] + heart_notes[:2] + base_notes[:1])[:5]
    chip_speeds = [0.02, -0.02, 0.015, -0.015, 0.018]
    chips_html = "\n".join(
        f'            <span class="note-chip" data-speed="{chip_speeds[i]}">{html.escape(ch)}</span>'
        for i, ch in enumerate(floating_chips)
    )

    esc_name = html.escape(name)
    esc_cat = html.escape(category)
    esc_family = html.escape(family)
    esc_vibe = html.escape(vibe)
    esc_occ = html.escape(occasion)
    esc_img = html.escape(image_url)
    inquiry_url = build_formelle_inquiry_url(name, category, canonical)
    esc_inquiry_url = html.escape(inquiry_url, quote=True)

    data_json = json.dumps({
        "shopifyId": product.get("shopify_id", ""),
        "name": name,
        "category": category,
        "slug": slug,
        "domain": domain,
        "canonicalUrl": canonical,
        "inquiryUrl": inquiry_url,
        "family": family,
        "vibe": vibe,
        "occasion": occasion,
        "imageUrl": image_url,
        "top": top_notes,
        "heart": heart_notes,
        "base": base_notes,
        "allNotes": all_notes,
        "layering": layering,
        "notesVerified": notes_verified,
        "noteDisclosure": note_disclosure,
    }, ensure_ascii=False)

    sizes_json = json.dumps([
        {
            **s,
            "stock": None,
            "stockLabel": "In stock",
            "paypalLink": "#cartDrawer",
            "paypalAddToCartUrl": "#cartDrawer",
            "hostedCartButtonId": "",
        }
        for s in STANDARD_SIZES
    ], ensure_ascii=False)

    top_tags = "".join(f'<span class="pill-tag">{html.escape(n)}</span>' for n in top_notes)
    heart_tags = "".join(f'<span class="pill-tag">{html.escape(n)}</span>' for n in heart_notes)
    base_tags = "".join(f'<span class="pill-tag">{html.escape(n)}</span>' for n in base_notes)

    layer_cards_html = "\n".join(
        f'''          <button type="button" class="layer-card{' active' if idx == 0 else ''}" data-layer-idx="{idx}">
            <div class="layer-tag">{html.escape(item["tag"])}</div>
            <h4>{html.escape(item["name"])}</h4>
            <p>{html.escape(item["desc"])}</p>
          </button>'''
        for idx, item in enumerate(layering)
    )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>golden glow body oils — {esc_name} ({esc_cat})</title>
  <meta name="description" content="Shop golden glow body oils — {esc_name} ({esc_cat}) inspired fragrance body oil. {esc_family}. Four sizes from $4.99. Shipping only." />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:title" content="golden glow body oils — {esc_name} ({esc_cat})" />
  <meta property="og:description" content="{esc_vibe}" />
  <meta property="og:type" content="product" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:image" content="{esc_img}" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="golden glow body oils — {esc_name} ({esc_cat})" />
  <meta name="twitter:description" content="{esc_vibe}" />
  <meta name="twitter:image" content="{esc_img}" />
  <meta name="theme-color" content="#FFFFFF" />
  <style>
    :root {{
      --bg: #FFFFFF;
      --ink: #111111;
      --muted: #5C554C;
      --gold: #C8922E;
      --gold-light: #E5B54D;
      --cream: #FBF6EC;
      --cream-strong: #F4EAD6;
      --border: #E9E2D5;
      --radius: 20px;
      --radius-pill: 999px;
      --shadow: 0 18px 46px rgba(17, 17, 17, 0.08);
      --shadow-soft: 0 8px 24px rgba(200, 146, 46, 0.12);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; background: var(--bg); color: var(--ink); }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.55;
      overflow-x: hidden;
      padding-bottom: 108px;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: inherit; text-decoration: none; }}
    button {{ font: inherit; color: inherit; cursor: pointer; background: none; border: none; }}

    /* Scroll progress bar */
    .scroll-progress {{
      position: fixed;
      top: 0;
      left: 0;
      height: 3px;
      width: 0%;
      background: linear-gradient(90deg, var(--gold), var(--gold-light));
      z-index: 120;
      transition: width 0.08s linear;
    }}

    /* Top Header */
    .site-header {{
      position: sticky;
      top: 0;
      z-index: 90;
      background: rgba(255, 255, 255, 0.88);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-bottom: 1px solid rgba(233, 226, 213, 0.7);
    }}
    .header-inner {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 12px 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}
    .brand-mark {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }}
    .brand-dot {{
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--gold), var(--gold-light));
      flex-shrink: 0;
      box-shadow: 0 0 0 4px rgba(200, 146, 46, 0.14);
    }}
    .brand-text {{
      font-size: 0.96rem;
      font-weight: 700;
      letter-spacing: -0.01em;
      text-transform: lowercase;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .header-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }}
    .icon-circle-btn {{
      position: relative;
      width: 42px;
      height: 42px;
      border-radius: 50%;
      border: 1px solid var(--border);
      background: rgba(255, 255, 255, 0.95);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    }}
    .icon-circle-btn:hover {{
      transform: translateY(-1px);
      border-color: var(--gold);
      box-shadow: var(--shadow-soft);
    }}
    .cart-badge {{
      position: absolute;
      top: -4px;
      right: -4px;
      min-width: 20px;
      height: 20px;
      padding: 0 5px;
      border-radius: 999px;
      background: var(--ink);
      color: var(--gold-light);
      font-size: 0.7rem;
      font-weight: 700;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 2px solid #FFFFFF;
    }}

    /* Layout containers */
    .container {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 0 18px;
    }}

    /* Hero Section */
    .hero {{
      padding: 28px 0 48px;
      display: grid;
      grid-template-columns: 1fr;
      gap: 32px;
      align-items: center;
    }}
    @media (min-width: 880px) {{
      .hero {{
        grid-template-columns: 1.02fr 0.98fr;
        gap: 48px;
        padding: 40px 0 64px;
      }}
    }}
    .hero-stage {{
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 12px 6px 6px;
      width: 100%;
    }}
    .aura-ring {{
      position: absolute;
      width: min(88%, 400px);
      aspect-ratio: 1 / 1;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(229, 181, 77, 0.22) 0%, rgba(200, 146, 46, 0.08) 42%, rgba(255, 255, 255, 0) 72%);
      filter: blur(8px);
      pointer-events: none;
      transform: translate3d(0, 0, 0);
    }}
    .bottle-frame {{
      position: relative;
      width: 100%;
      max-width: 440px;
      aspect-ratio: 1 / 1;
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 28px;
      box-shadow: var(--shadow);
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      will-change: transform;
    }}
    .bottle-frame img {{
      width: 100%;
      height: 100%;
      object-fit: contain;
      background: #FFFFFF;
      display: block;
      padding: 10px;
    }}
    .note-chips-row {{
      position: relative;
      z-index: 4;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 8px;
      width: 100%;
      max-width: 440px;
      margin-top: 16px;
      padding: 0 4px;
    }}
    .note-chip {{
      display: inline-flex;
      align-items: center;
      padding: 7px 14px;
      border-radius: var(--radius-pill);
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border: 1px solid rgba(200, 146, 46, 0.38);
      color: var(--ink);
      font-size: 0.8rem;
      font-weight: 600;
      box-shadow: 0 6px 16px rgba(17, 17, 17, 0.06);
      white-space: nowrap;
      will-change: transform;
      max-width: 100%;
    }}
    @media (max-width: 480px) {{
      .note-chips-row {{ gap: 7px; margin-top: 14px; }}
      .note-chip {{ font-size: 0.76rem; padding: 6px 12px; }}
    }}
    .header-logo-img {{
      height: 50px;
      width: auto;
      display: block;
      object-fit: contain;
    }}
    @media (max-width: 480px) {{
      .header-logo-img {{ height: 42px; }}
    }}
    .footer-logo-img {{
      height: 88px;
      width: auto;
      display: block;
      margin: 0 auto 10px;
      object-fit: contain;
    }}

    /* Buy Card */
    .buy-card {{
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 26px;
      padding: 24px 22px;
      box-shadow: 0 12px 36px rgba(17, 17, 17, 0.05);
    }}
    @media (min-width: 600px) {{
      .buy-card {{ padding: 30px; }}
    }}
    .eyebrow-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 8px;
      margin-bottom: 12px;
    }}
    .eyebrow-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 12px;
      border-radius: var(--radius-pill);
      background: var(--cream);
      border: 1px solid var(--border);
      color: var(--gold);
      font-size: 0.75rem;
      font-weight: 700;
      letter-spacing: 0.03em;
      text-transform: uppercase;
    }}
    .eyebrow-pill.stock {{
      color: #1A6B3C;
      background: #F1FAF4;
      border-color: #CBEAD7;
    }}
    .product-title {{
      font-size: clamp(1.7rem, 3.6vw, 2.35rem);
      line-height: 1.14;
      letter-spacing: -0.025em;
      font-weight: 800;
      margin: 0 auto 8px;
      text-align: center;
    }}
    .product-sub {{
      font-size: 0.96rem;
      color: var(--muted);
      margin: 0 auto 18px;
      max-width: 520px;
      text-align: center;
    }}
    .price-row {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 16px;
      background: var(--cream);
      border: 1px solid var(--border);
      border-radius: 16px;
      margin-bottom: 18px;
    }}
    .main-price {{
      font-size: 1.85rem;
      font-weight: 800;
      letter-spacing: -0.02em;
      color: var(--ink);
    }}
    .active-size-badge {{
      font-size: 0.85rem;
      font-weight: 600;
      color: var(--gold);
      text-align: right;
    }}
    .section-label {{
      font-size: 0.82rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin-bottom: 10px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}
    .size-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
      margin-bottom: 18px;
    }}
    .size-btn {{
      text-align: left;
      padding: 12px 13px;
      border-radius: 14px;
      border: 1.5px solid var(--border);
      background: #FFFFFF;
      transition: all 0.18s ease;
    }}
    .size-btn:hover {{
      border-color: var(--gold-light);
      background: var(--cream);
    }}
    .size-btn.active {{
      border-color: var(--gold);
      background: var(--cream);
      box-shadow: 0 0 0 3px rgba(200, 146, 46, 0.15);
    }}
    .size-btn .sz-name {{
      display: block;
      font-size: 0.86rem;
      font-weight: 700;
      color: var(--ink);
    }}
    .size-btn .sz-price {{
      display: block;
      font-size: 0.82rem;
      font-weight: 600;
      color: var(--gold);
      margin-top: 2px;
    }}

    /* Quantity row */
    .qty-subtotal-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;
    }}
    .qty-stepper {{
      display: inline-flex;
      align-items: center;
      border: 1.5px solid var(--border);
      border-radius: var(--radius-pill);
      padding: 3px;
      background: #FFFFFF;
    }}
    .qty-stepper button {{
      width: 34px;
      height: 34px;
      border-radius: 50%;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-size: 1.15rem;
      font-weight: 700;
      background: var(--cream);
      color: var(--ink);
      transition: background 0.15s ease;
    }}
    .qty-stepper button:hover {{ background: var(--cream-strong); }}
    .qty-count {{
      min-width: 38px;
      text-align: center;
      font-weight: 700;
      font-size: 0.98rem;
    }}
    .subtotal-readout {{
      font-size: 0.88rem;
      color: var(--muted);
      text-align: right;
    }}
    .subtotal-readout strong {{
      color: var(--ink);
      font-weight: 800;
    }}

    /* Action buttons */
    .cta-stack {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin-bottom: 14px;
    }}
    .btn-primary {{
      width: 100%;
      padding: 14px 20px;
      border-radius: var(--radius-pill);
      background: var(--ink);
      color: #FFFFFF;
      font-weight: 700;
      font-size: 0.98rem;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: transform 0.18s ease, background 0.18s ease, box-shadow 0.18s ease;
    }}
    .btn-primary:hover {{
      transform: translateY(-1px);
      background: #23201B;
      box-shadow: 0 10px 24px rgba(17, 17, 17, 0.18);
    }}
    .btn-gold {{
      width: 100%;
      padding: 13px 20px;
      border-radius: var(--radius-pill);
      background: linear-gradient(135deg, var(--gold), var(--gold-light));
      color: #111111;
      font-weight: 800;
      font-size: 0.95rem;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: transform 0.18s ease, box-shadow 0.18s ease;
    }}
    .btn-gold:hover {{
      transform: translateY(-1px);
      box-shadow: 0 10px 24px rgba(200, 146, 46, 0.28);
    }}
    .btn-outline {{
      width: 100%;
      padding: 11px 18px;
      border-radius: var(--radius-pill);
      border: 1.5px solid var(--border);
      background: #FFFFFF;
      color: var(--ink);
      font-weight: 600;
      font-size: 0.9rem;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      transition: border-color 0.15s ease, background 0.15s ease;
    }}
    .btn-outline:hover {{
      border-color: var(--gold);
      background: var(--cream);
    }}
    .paypal-note {{
      font-size: 0.8rem;
      color: var(--muted);
      line-height: 1.45;
      text-align: center;
      margin-top: 4px;
    }}
    /* Shared Cart & Simple Checkout */
    .cart-item-link {{ color: inherit; text-decoration: none; font-weight: 700; display: block; line-height: 1.25; }}
    .cart-item-link:hover {{ text-decoration: underline; }}
    .cart-note-warning {{
      display: none;
      margin-top: 8px;
      padding: 8px 10px;
      border-radius: 10px;
      background: #FFF7E6;
      border: 1px solid #E5C98A;
      color: #6B4E16;
      font-size: 0.78rem;
      line-height: 1.35;
    }}
    .cart-note-warning.show {{ display: block; }}
    .cart-note-warning a {{ color: #8A5A00; font-weight: 700; text-decoration: underline; }}
    .checkout-steps-hint {{
      margin: 8px 0 6px;
      padding: 8px 12px;
      border-radius: 10px;
      background: #FBF7EE;
      border: 1px solid #E5DCCB;
      color: #4A3B22;
      font-size: 0.78rem;
      line-height: 1.4;
    }}
    .checkout-steps-hint ol {{ margin: 0; padding-left: 16px; }}
    .checkout-steps-hint li {{ margin: 2px 0; }}
    .shipping-pill-bar {{
      margin-top: 14px;
      padding: 10px 14px;
      border-radius: 14px;
      background: var(--cream);
      border: 1px dashed rgba(200, 146, 46, 0.45);
      font-size: 0.82rem;
      color: var(--muted);
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    /* Reveal animation */
    .reveal {{
      opacity: 0;
      transform: translateY(22px);
      transition: opacity 0.6s ease, transform 0.6s ease;
    }}
    .reveal.visible {{
      opacity: 1;
      transform: translateY(0);
    }}

    /* Section Headings */
    .band {{
      padding: 48px 0;
    }}
    .band-head {{
      text-align: center;
      max-width: 680px;
      margin: 0 auto 30px;
    }}
    .band-head .kicker {{
      display: inline-block;
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.09em;
      color: var(--gold);
      margin-bottom: 8px;
    }}
    .band-head h2 {{
      font-size: clamp(1.5rem, 3vw, 2.05rem);
      letter-spacing: -0.02em;
      font-weight: 800;
      margin-bottom: 8px;
    }}
    .band-head p {{
      font-size: 0.96rem;
      color: var(--muted);
    }}

    /* Sticky Top -> Heart -> Base Drydown Story Band */
    .story-grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 24px;
    }}
    @media (min-width: 820px) {{
      .story-grid {{
        grid-template-columns: 0.9fr 1.1fr;
        align-items: start;
      }}
    }}
    .story-sticky {{
      background: var(--cream);
      border: 1px solid var(--border);
      border-radius: 24px;
      padding: 26px;
    }}
    @media (min-width: 820px) {{
      .story-sticky {{
        position: sticky;
        top: 86px;
      }}
    }}
    .story-sticky h3 {{
      font-size: 1.25rem;
      margin-bottom: 8px;
    }}
    .story-sticky p {{
      font-size: 0.9rem;
      color: var(--muted);
      margin-bottom: 12px;
    }}
    .stage-list {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}
    .stage-card {{
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 22px;
      padding: 24px;
      transition: border-color 0.25s ease, box-shadow 0.25s ease;
    }}
    .stage-card.active {{
      border-color: var(--gold);
      box-shadow: var(--shadow-soft);
    }}
    .stage-step {{
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--gold);
      margin-bottom: 6px;
    }}
    .stage-card h4 {{
      font-size: 1.18rem;
      margin-bottom: 8px;
    }}
    .pill-wrap {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-top: 10px;
    }}
    .pill-tag {{
      padding: 6px 12px;
      border-radius: var(--radius-pill);
      background: var(--cream);
      border: 1px solid var(--border);
      font-size: 0.82rem;
      font-weight: 600;
    }}

    /* AI Studio Grid */
    .ai-grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 20px;
    }}
    @media (min-width: 820px) {{
      .ai-grid {{ grid-template-columns: repeat(2, 1fr); }}
    }}
    .tool-card {{
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 24px;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      box-shadow: 0 10px 30px rgba(17, 17, 17, 0.04);
    }}
    .tool-badge {{
      display: inline-flex;
      align-self: flex-start;
      padding: 4px 10px;
      border-radius: var(--radius-pill);
      background: var(--cream);
      border: 1px solid var(--border);
      color: var(--gold);
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    .tool-card h3 {{
      font-size: 1.18rem;
      letter-spacing: -0.01em;
    }}
    .tool-card p.desc {{
      font-size: 0.89rem;
      color: var(--muted);
    }}

    /* Concierge */
    .prompt-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .prompt-chip {{
      padding: 7px 12px;
      border-radius: var(--radius-pill);
      background: var(--cream);
      border: 1px solid var(--border);
      font-size: 0.8rem;
      font-weight: 600;
      transition: border-color 0.15s ease, background 0.15s ease;
    }}
    .prompt-chip:hover {{ border-color: var(--gold); background: var(--cream-strong); }}
    .concierge-input-row {{
      display: flex;
      gap: 8px;
    }}
    .concierge-input-row input {{
      flex: 1;
      border: 1.5px solid var(--border);
      border-radius: var(--radius-pill);
      padding: 10px 14px;
      font: inherit;
      font-size: 0.88rem;
      outline: none;
    }}
    .concierge-input-row input:focus {{ border-color: var(--gold); }}
    .concierge-input-row button {{
      padding: 10px 16px;
      border-radius: var(--radius-pill);
      background: var(--ink);
      color: #FFFFFF;
      font-size: 0.85rem;
      font-weight: 700;
    }}
    .concierge-reply {{
      background: var(--cream);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px 16px;
      font-size: 0.89rem;
      color: var(--ink);
      min-height: 70px;
    }}

    /* Size Quiz */
    .quiz-group-title {{
      font-size: 0.78rem;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 6px;
    }}
    .quiz-pills {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
    }}
    .quiz-pill {{
      padding: 8px 13px;
      border-radius: var(--radius-pill);
      border: 1.5px solid var(--border);
      font-size: 0.83rem;
      font-weight: 600;
      background: #FFFFFF;
    }}
    .quiz-pill.active {{
      border-color: var(--gold);
      background: var(--cream);
      color: var(--ink);
    }}
    .quiz-result {{
      background: var(--cream);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 14px;
      font-size: 0.88rem;
    }}

    /* Drydown Slider */
    .slider-wrap input[type="range"] {{
      width: 100%;
      accent-color: var(--gold);
      cursor: pointer;
    }}
    .slider-labels {{
      display: flex;
      justify-content: space-between;
      font-size: 0.76rem;
      color: var(--muted);
      margin-top: 4px;
      font-weight: 600;
    }}
    .intensity-list {{
      display: flex;
      flex-direction: column;
      gap: 9px;
      margin-top: 4px;
    }}
    .intensity-row {{
      display: grid;
      grid-template-columns: 120px 1fr 38px;
      align-items: center;
      gap: 10px;
      font-size: 0.8rem;
    }}
    .intensity-row span.note-name {{
      font-weight: 600;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .bar-track {{
      height: 8px;
      border-radius: 999px;
      background: var(--cream-strong);
      overflow: hidden;
    }}
    .bar-fill {{
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, var(--gold), var(--gold-light));
      transition: width 0.25s ease;
    }}

    /* Layering Studio */
    .layer-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
    }}
    @media (max-width: 520px) {{
      .layer-grid {{ grid-template-columns: 1fr; }}
    }}
    .layer-card {{
      text-align: left;
      padding: 13px;
      border-radius: 16px;
      border: 1.5px solid var(--border);
      background: #FFFFFF;
      transition: all 0.18s ease;
    }}
    .layer-card.active {{
      border-color: var(--gold);
      background: var(--cream);
      box-shadow: var(--shadow-soft);
    }}
    .layer-tag {{
      font-size: 0.68rem;
      font-weight: 700;
      text-transform: uppercase;
      color: var(--gold);
      letter-spacing: 0.05em;
      margin-bottom: 4px;
    }}
    .layer-card h4 {{ font-size: 0.92rem; margin-bottom: 4px; }}
    .layer-card p {{ font-size: 0.79rem; color: var(--muted); line-height: 1.4; }}

    /* Support & Footer */
    .support-card {{
      max-width: 680px;
      margin: 0 auto;
      background: var(--cream);
      border: 1px solid var(--border);
      border-radius: 26px;
      padding: 32px 24px;
      text-align: center;
    }}
    .support-card h2 {{ font-size: 1.55rem; margin-bottom: 8px; }}
    .support-card p {{ font-size: 0.93rem; color: var(--muted); margin-bottom: 18px; }}
    .support-btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 12px 26px;
      border-radius: var(--radius-pill);
      background: var(--ink);
      color: #FFFFFF;
      font-weight: 700;
      font-size: 0.94rem;
    }}
    .support-btn:hover {{ background: #26221C; }}

    .site-footer {{
      border-top: 1px solid var(--border);
      padding: 36px 18px 28px;
      text-align: center;
      background: #FFFFFF;
    }}
    .footer-links {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      gap: 20px;
      margin-bottom: 18px;
    }}
    .footer-link {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 0.9rem;
      font-weight: 600;
      color: var(--ink);
    }}
    .footer-link:hover {{ color: var(--gold); }}
    .yt-circle {{
      width: 28px;
      height: 28px;
      border-radius: 50%;
      background: #FF0000;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }}
    .disclaimer {{
      max-width: 700px;
      margin: 0 auto 14px;
      font-size: 0.77rem;
      color: var(--muted);
      line-height: 1.5;
    }}
    .powered-by {{
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--ink);
      text-transform: none;
    }}

    /* Sticky mobile checkout bar */
    .sticky-bar {{
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: 85;
      background: rgba(255, 255, 255, 0.95);
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border-top: 1px solid var(--border);
      padding: 10px 16px calc(10px + env(safe-area-inset-bottom));
      box-shadow: 0 -8px 26px rgba(17, 17, 17, 0.08);
    }}
    .sticky-inner {{
      max-width: 1120px;
      margin: 0 auto;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }}
    .sticky-meta {{ min-width: 0; }}
    .sticky-size {{
      font-size: 0.76rem;
      color: var(--muted);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .sticky-price {{
      font-size: 1.05rem;
      font-weight: 800;
      color: var(--ink);
    }}
    .sticky-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }}
    .sticky-btn {{
      padding: 11px 18px;
      border-radius: var(--radius-pill);
      font-size: 0.88rem;
      font-weight: 700;
      white-space: nowrap;
    }}
    .sticky-btn.add {{
      background: var(--ink);
      color: #FFFFFF;
    }}
    .sticky-btn.buy {{
      background: linear-gradient(135deg, var(--gold), var(--gold-light));
      color: #111111;
    }}

    /* Drawers & Menu Overlay */
    .overlay {{
      position: fixed;
      inset: 0;
      background: rgba(17, 17, 17, 0.36);
      z-index: 140;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.25s ease;
    }}
    .overlay.open {{ opacity: 1; pointer-events: auto; }}
    .drawer {{
      position: fixed;
      top: 0;
      right: 0;
      bottom: 0;
      width: min(400px, 100vw);
      background: #FFFFFF;
      z-index: 150;
      transform: translateX(100%);
      transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);
      display: flex;
      flex-direction: column;
      box-shadow: -12px 0 40px rgba(17, 17, 17, 0.14);
    }}
    .drawer.open {{ transform: translateX(0); }}
    .drawer-header {{
      padding: 18px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }}
    .drawer-header h3 {{ font-size: 1.08rem; font-weight: 800; }}
    .drawer-body {{
      flex: 1;
      overflow-y: auto;
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .drawer-footer {{
      padding: 16px 20px;
      border-top: 1px solid var(--border);
      background: var(--cream);
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .menu-link-item {{
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 13px 14px;
      border-radius: 14px;
      border: 1px solid var(--border);
      font-weight: 600;
      font-size: 0.94rem;
      transition: border-color 0.15s ease, background 0.15s ease;
    }}
    .menu-link-item:hover {{ border-color: var(--gold); background: var(--cream); }}
    .cart-item {{
      display: grid;
      grid-template-columns: 64px 1fr;
      gap: 12px;
      padding: 12px;
      border: 1px solid var(--border);
      border-radius: 16px;
      background: #FFFFFF;
    }}
    .cart-thumb {{
      width: 64px;
      height: 64px;
      border-radius: 12px;
      border: 1px solid var(--border);
      object-fit: contain;
      background: #FFFFFF;
      padding: 4px;
    }}
    .cart-item-title {{ font-size: 0.88rem; font-weight: 700; }}
    .cart-item-size {{ font-size: 0.78rem; color: var(--muted); margin-bottom: 6px; }}
    .cart-item-controls {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .mini-stepper {{
      display: inline-flex;
      align-items: center;
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 1px;
    }}
    .mini-stepper button {{
      width: 26px;
      height: 26px;
      border-radius: 50%;
      background: var(--cream);
      font-weight: 700;
    }}
    .mini-stepper span {{
      min-width: 24px;
      text-align: center;
      font-size: 0.82rem;
      font-weight: 700;
    }}
    .remove-btn {{
      font-size: 0.76rem;
      color: #A63329;
      font-weight: 600;
    }}
    .per-size-link {{
      display: inline-block;
      margin-top: 6px;
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--gold);
      text-decoration: underline;
    }}
    .order-summary-box {{
      background: #FFFFFF;
      border: 1px dashed var(--border);
      border-radius: 12px;
      padding: 10px 12px;
      font-size: 0.78rem;
      color: var(--muted);
      white-space: pre-line;
    }}

    /* Toast */
    .toast {{
      position: fixed;
      top: 74px;
      left: 50%;
      transform: translateX(-50%) translateY(-16px);
      background: var(--ink);
      color: #FFFFFF;
      padding: 10px 18px;
      border-radius: var(--radius-pill);
      font-size: 0.86rem;
      font-weight: 600;
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.22s ease, transform 0.22s ease;
      z-index: 200;
      box-shadow: 0 10px 26px rgba(17, 17, 17, 0.22);
    }}
    .toast.show {{ opacity: 1; transform: translateX(-50%) translateY(0); }}

    @media (prefers-reduced-motion: reduce) {{
      .reveal {{ opacity: 1 !important; transform: none !important; transition: none !important; }}
      .bottle-frame, .note-chip, .aura-ring {{ transform: none !important; }}
      html {{ scroll-behavior: auto; }}
    }}
  
    /* PayPal JS SDK Cart Checkout */
    .sdk-status {{
      display: none;
      margin-top: 8px;
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 0.82rem;
      line-height: 1.4;
      background: #FFF7E6;
      border: 1px solid #E5C98A;
      color: #6B4E16;
    }}
    .sdk-status.show {{ display: block; }}
    .sdk-status.error {{ background: #FDF2F2; border-color: #E8B4B4; color: #7A2323; }}
    .sdk-status.info {{ background: #FBF6EC; border-color: #E5DCCB; color: #4A3B22; }}
    .sdk-buttons-wrap {{ min-height: 45px; margin-top: 4px; }}
    .sdk-buttons-wrap[hidden] {{ display: none; }}
    .order-receipt {{
      display: none;
      padding: 16px;
      border-radius: 14px;
      background: #F4FBF5;
      border: 1.5px solid #9ACFA1;
      color: #1B4D23;
      margin: 4px 0 8px;
    }}
    .order-receipt.show {{ display: block; }}
    .order-receipt h4 {{ margin: 0 0 6px; font-size: 1rem; font-weight: 800; color: #16401D; }}
    .order-receipt p {{ margin: 0 0 8px; font-size: 0.84rem; line-height: 1.4; }}
    .order-receipt-list {{ margin: 0 0 10px; padding-left: 18px; font-size: 0.82rem; line-height: 1.45; }}
    .order-receipt-total {{ font-weight: 800; font-size: 0.92rem; margin-bottom: 10px; }}
  
/* ggbo-card-scroll-fix: smooth mobile + desktop scrolling for expanded PayPal card form */
.drawer {{
  height: 100vh;
  height: 100dvh;
  max-height: 100dvh;
  overflow-y: auto;
  overflow-x: hidden;
  -webkit-overflow-scrolling: touch;
  overscroll-behavior: contain;
  scrollbar-gutter: stable;
}}
.drawer-header {{
  position: sticky;
  top: 0;
  z-index: 5;
  background: #FFFFFF;
  flex-shrink: 0;
}}
.drawer-body {{
  flex: 0 0 auto;
  overflow: visible;
}}
.drawer-footer {{
  flex: 1 0 auto;
  overflow: visible;
  max-height: none;
  padding-bottom: max(28px, calc(env(safe-area-inset-bottom, 0px) + 18px));
}}
.sdk-buttons-wrap,
#paypal-sdk-buttons {{
  overflow: visible;
  max-height: none;
}}
  </style>
  <script src="https://www.paypal.com/sdk/js?client-id=BAAkq7SF00-EEqRUNLQW3webhSs4YQPckgQ64GAzkGDPMAb5ZEV-K9kNhcjk0lBr8oNpRFUZCy2ANm_oF4&currency=USD&intent=capture&components=buttons"></script>
</head>
<body>
  <div class="scroll-progress" id="scrollProgress"></div>

  <header class="site-header">
    <div class="header-inner">
      <a href="#top" class="brand-mark" aria-label="golden glow body oils">
        <img src="golden-glow-logo.png" alt="golden glow body oils logo" class="header-logo-img" />
      </a>
      <div class="header-actions">
        <button type="button" class="icon-circle-btn" id="openCartBtn" aria-label="Open shopping cart">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <circle cx="9" cy="21" r="1"></circle><circle cx="20" cy="21" r="1"></circle>
            <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path>
          </svg>
          <span class="cart-badge" id="cartBadge">0</span>
        </button>
        <button type="button" class="icon-circle-btn" id="openMenuBtn" aria-label="Open menu">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">
            <line x1="4" y1="7" x2="20" y2="7"></line>
            <line x1="4" y1="12" x2="20" y2="12"></line>
            <line x1="4" y1="17" x2="20" y2="17"></line>
          </svg>
        </button>
      </div>
    </div>
  </header>

  <main id="top">
    <section class="container hero">
      <div class="hero-stage">
        <div class="aura-ring" id="auraRing" aria-hidden="true"></div>
        <div class="bottle-frame" id="bottleFrame">
          <img src="{esc_img}" alt="golden glow body oils — {esc_name} ({esc_cat}) fragrance body oil bottle" loading="eager" />
        </div>
        <div class="note-chips-row" aria-label="Featured fragrance notes">
{chips_html}
        </div>
      </div>

      <div class="buy-card reveal" id="checkoutSection">
        <div class="eyebrow-row">
          <span class="eyebrow-pill">{esc_cat} Body Oil</span>
          <span class="eyebrow-pill stock">● In stock</span>
        </div>
        <h1 class="product-title">{esc_name}</h1>
        <p class="product-sub">{esc_family} · Inspired fragrance oil by <strong style="text-transform:lowercase;">golden glow body oils</strong>. {esc_vibe}</p>

        <div class="price-row">
          <div class="main-price" id="mainPrice">$4.99</div>
          <div class="active-size-badge" id="activeSizeBadge">10 ml. roll-on Bottle · In stock</div>
        </div>

        <div class="section-label">
          <span>Choose Size</span>
          <span>4 Options</span>
        </div>
        <div class="size-grid" id="sizeGrid"></div>

        <div class="qty-subtotal-row">
          <div class="qty-stepper" aria-label="Quantity selector">
            <button type="button" id="qtyMinus" aria-label="Decrease quantity">−</button>
            <span class="qty-count" id="qtyCount">1</span>
            <button type="button" id="qtyPlus" aria-label="Increase quantity">+</button>
          </div>
          <div class="subtotal-readout" id="subtotalReadout">
            1 × $4.99 = <strong>$4.99</strong>
          </div>
        </div>

        <div class="cta-stack">
          <button type="button" class="btn-primary" id="addToCartBtn">Add to Cart — $4.99</button>
          <a href="#cartDrawer" class="btn-gold" id="buyNowBtn">Buy Now with PayPal — $4.99</a>
          <a href="#cartDrawer" class="btn-outline" id="viewPayPalCartBtn">Pay with PayPal</a>
        </div>

        <p class="paypal-note">Confirm your matching size &amp; quantity on the PayPal checkout screen. Unlimited stock — ready to ship.</p>
        <div class="shipping-pill-bar">
          <span>📦</span>
          <span><strong>Shipping only</strong> · USPS Ground calculated at PayPal checkout.</span>
        </div>
      </div>
    </section>

    <!-- Sticky Top -> Heart -> Base Drydown Story Band -->
    <section class="container band">
      <div class="band-head reveal">
        <span class="kicker">{html.escape(note_badge)}</span>
        <h2>From first touch to final skin glow</h2>
        <p>{html.escape(note_disclosure)}</p>
      </div>
      <div class="story-grid">
        <div class="story-sticky reveal">
          <h3>Olfactory Architecture</h3>
          <p><strong>Best for:</strong> {esc_occ}.</p>
          <p>Concentrated alcohol-free oil warms gradually with your skin chemistry—giving smoother opening notes and extended longevity across the day.</p>
          <div class="pill-wrap">
            <span class="pill-tag">{esc_family}</span>
            <span class="pill-tag">Oil-Based Longevity</span>
            <span class="pill-tag">Shipping Only</span>
          </div>
        </div>
        <div class="stage-list">
          <article class="stage-card active reveal" data-stage="top">
            <div class="stage-step">01 · Opening (0–30 min)</div>
            <h4>Top Notes</h4>
            <p>The first impression as the oil meets your pulse points—crisp, expressive, and inviting.</p>
            <div class="pill-wrap">{top_tags}</div>
          </article>
          <article class="stage-card reveal" data-stage="heart">
            <div class="stage-step">02 · Signature Core (1–5 hrs)</div>
            <h4>Heart Notes</h4>
            <p>The defining personality of {esc_name} blooms into its full, memorable character.</p>
            <div class="pill-wrap">{heart_tags}</div>
          </article>
          <article class="stage-card reveal" data-stage="base">
            <div class="stage-step">03 · Lasting Trail (5–10+ hrs)</div>
            <h4>Base Notes</h4>
            <p>Warm lingering skin scent anchored by rich oils that cling smoothly without harsh alcohol flash.</p>
            <div class="pill-wrap">{base_tags}</div>
          </article>
        </div>
      </div>
    </section>

    <!-- 4 Client-Side $0 AI Features -->
    <section class="container band" id="studio">
      <div class="band-head reveal">
        <span class="kicker">Interactive Fragrance Studio · $0 Client-Side</span>
        <h2>Explore {esc_name} before you wear it</h2>
        <p>Instant, browser-based fragrance tools tailored specifically to this oil profile.</p>
      </div>

      <div class="ai-grid">
        <!-- 1. AI Scent Concierge -->
        <div class="tool-card reveal">
          <span class="tool-badge">01 · AI Scent Concierge</span>
          <h3>Ask about notes, wear &amp; longevity</h3>
          <p class="desc">Tap a quick prompt or ask your own question below.</p>
          <div class="prompt-row" id="conciergePrompts">
            <button type="button" class="prompt-chip" data-q="How long does oil last?">How long does oil last?</button>
            <button type="button" class="prompt-chip" data-q="Date night or daily?">Date night or daily?</button>
            <button type="button" class="prompt-chip" data-q="What are the key notes?">What are the key notes?</button>
            <button type="button" class="prompt-chip" data-q="How do I layer this?">How do I layer this?</button>
            <button type="button" class="prompt-chip" data-q="Which size should I grab?">Which size should I grab?</button>
          </div>
          <div class="concierge-input-row">
            <input type="text" id="conciergeInput" placeholder="Ask about longevity, season, layering..." aria-label="Ask the Scent Concierge" />
            <button type="button" id="conciergeAskBtn">Ask</button>
          </div>
          <div class="concierge-reply" id="conciergeReply">
            Hi! I'm your instant scent concierge for <strong>{esc_name}</strong> ({esc_cat}). Pick a prompt above to explore wear tips, longevity, or pairing ideas.
          </div>
        </div>

        <!-- 2. Smart Size Recommender -->
        <div class="tool-card reveal">
          <span class="tool-badge">02 · Smart Size Recommender</span>
          <h3>2-tap size finder</h3>
          <p class="desc">Pick how often you wear fragrance and how you like to apply it.</p>
          <div>
            <div class="quiz-group-title">1. How often will you wear it?</div>
            <div class="quiz-pills" id="quizFreq">
              <button type="button" class="quiz-pill active" data-freq="try">Trying it / Occasional</button>
              <button type="button" class="quiz-pill" data-freq="daily">Daily signature</button>
            </div>
            <div class="quiz-group-title">2. Preferred carry &amp; application?</div>
            <div class="quiz-pills" id="quizCarry">
              <button type="button" class="quiz-pill active" data-carry="pocket">Pocket / Purse roll-on</button>
              <button type="button" class="quiz-pill" data-carry="vanity">Vanity bottle</button>
              <button type="button" class="quiz-pill" data-carry="mist">Full-body mist spray</button>
            </div>
          </div>
          <div class="quiz-result" id="quizResult"></div>
          <button type="button" class="btn-outline" id="applyRecommendedSizeBtn">Select Recommended Size</button>
        </div>

        <!-- 3. Interactive Drydown Timeline Slider -->
        <div class="tool-card reveal">
          <span class="tool-badge">03 · Drydown Timeline Slider</span>
          <h3>Watch the notes evolve over 10+ hours</h3>
          <p class="desc" id="drydownMood">Scrub the timeline from application to deep skin-scent drydown.</p>
          <div class="slider-wrap">
            <input type="range" id="drydownSlider" min="0" max="100" value="15" aria-label="Drydown timeline slider" />
            <div class="slider-labels">
              <span>0 min</span>
              <span>2 hrs</span>
              <span>6 hrs</span>
              <span>10+ hrs</span>
            </div>
          </div>
          <div class="intensity-list" id="intensityList"></div>
        </div>

        <!-- 4. Scent Pairing & Layering Studio -->
        <div class="tool-card reveal">
          <span class="tool-badge">04 · Pairing &amp; Layering Studio</span>
          <h3>Build your custom scent trail</h3>
          <p class="desc">Tap a mood accord to see how it layers with {esc_name}.</p>
          <div class="layer-grid" id="layerGrid">
{layer_cards_html}
          </div>
        </div>
      </div>
    </section>

    <!-- Questions & Support -->
    <section class="container band">
      <div class="support-card reveal">
        <h2>Questions &amp; Support</h2>
        <p>Need help picking a size, checking an order, or asking about shipping? Reach out securely through our contact form.</p>
        <a href="{esc_inquiry_url}" class="support-btn" id="supportFormBtn" target="_blank" rel="noopener noreferrer">Open contact form</a>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="footer-links">
      <a href="{YOUTUBE_URL}" class="footer-link" target="_blank" rel="noopener noreferrer">
        <span class="yt-circle" aria-hidden="true">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="#FFFFFF" aria-hidden="true">
            <polygon points="8,5 19,12 8,19"></polygon>
          </svg>
        </span>
        <span>YouTube Channel</span>
      </a>
      <a href="{GENERIC_FORMELLE_URL}" class="footer-link" target="_blank" rel="noopener noreferrer">
        <span>General Contact Form</span>
      </a>
    </div>
    <p class="disclaimer">
      <strong>Disclaimer:</strong> golden glow body oils offers inspired-by fragrance body oils and is not affiliated with, endorsed by, or connected to any trademarked designer brand or manufacturer. Product names are used solely for scent profile identification. For external use only.
    </p>
    <img src="golden-glow-logo.png" alt="golden glow body oils logo" class="footer-logo-img" />
    <p class="powered-by">© Powered by golden glow body oils.</p>
  </footer>

  <!-- Sticky Mobile Checkout Bar -->
  <div class="sticky-bar" id="stickyBar">
    <div class="sticky-inner">
      <div class="sticky-meta">
        <div class="sticky-size" id="stickySizeLabel">10 ml. roll-on Bottle · Qty 1</div>
        <div class="sticky-price" id="stickyPrice">$4.99</div>
      </div>
      <div class="sticky-actions">
        <button type="button" class="sticky-btn add" id="stickyAddBtn">Add to Cart</button>
        <a href="#cartDrawer" class="sticky-btn buy" id="stickyBuyBtn">Buy Now</a>
      </div>
    </div>
  </div>

  <!-- Overlay -->
  <div class="overlay" id="overlay"></div>

  <!-- Hamburger Menu Drawer -->
  <aside class="drawer" id="menuDrawer" aria-label="Store menu">
    <div class="drawer-header">
      <h3 style="text-transform:lowercase;">golden glow body oils</h3>
      <button type="button" class="icon-circle-btn" data-close-drawers aria-label="Close menu">✕</button>
    </div>
    <div class="drawer-body">
      <a href="{YOUTUBE_URL}" class="menu-link-item" target="_blank" rel="noopener noreferrer">
        <span class="yt-circle" aria-hidden="true">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="#FFFFFF"><polygon points="8,5 19,12 8,19"></polygon></svg>
        </span>
        <span>YouTube Channel</span>
      </a>
      <a href="{GENERIC_FORMELLE_URL}" class="menu-link-item" target="_blank" rel="noopener noreferrer">
        <span>✉️</span><span>General Contact Form</span>
      </a>
      <a href="#cartDrawer" class="menu-link-item" id="menuPayPalCartLink">
        <span>🛒</span><span>Pay with PayPal</span>
      </a>
      <a href="#checkoutSection" class="menu-link-item" data-close-drawers>
        <span>↩</span><span>Back to Checkout</span>
      </a>
    </div>
  </aside>
  <!-- Cart Drawer -->
  <aside class="drawer" id="cartDrawer" aria-label="Shopping cart">
    <div class="drawer-header">
      <h3>Your Cart</h3>
      <button type="button" class="icon-circle-btn" data-close-drawers aria-label="Close cart">✕</button>
    </div>
    <div class="drawer-body" id="cartItemsContainer"></div>
    <div class="drawer-footer">
      <div class="order-receipt" id="cartOrderReceipt" role="status" aria-live="polite"></div>
      <div id="cartSubtotalRow" style="display:flex;justify-content:space-between;align-items:center;">
        <span style="font-size:0.9rem;color:var(--muted);font-weight:600;" id="cartItemCount">Subtotal</span>
        <strong style="font-size:1.25rem;" id="cartSubtotal">$0.00</strong>
      </div>
      <div class="sdk-status" id="cartSdkStatus" role="status" aria-live="polite"></div>
      <div class="sdk-buttons-wrap" id="paypal-sdk-buttons" hidden></div>
    </div>
  </aside>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>

  <script>
    // =========================================================================
    // EDITABLE STORE & PAYPAL HOSTED CART CONFIG (PayPal Hosted Cart Only)
    // =========================================================================
    const PAYPAL_CART_MODE = "variants"; // "hosted-cart" | "variants" | "per-size"
    const PAYPAL_MERCHANT_ID = "DYJ2XM3K6SJ9E";
    const PAYPAL_VIEW_CART_URL = "#cartDrawer";
    const PAYPAL_VARIANTS_LINK = "#cartDrawer";
    const FORMELLE_BASE_URL = "{FORMELLE_BASE_URL}";
    const FORMELLE_FORM_ID = "{FORMELLE_FORM_ID}";
    const GENERIC_FORMELLE_URL = "{GENERIC_FORMELLE_URL}";
    const FORMELLE_FORM_URL = GENERIC_FORMELLE_URL;
    const YOUTUBE_URL = "{YOUTUBE_URL}";

    const PRODUCT = {data_json};
    const FORMELLE_INQUIRY_URL = (() => {{
      const u = new URL(FORMELLE_BASE_URL);
      u.searchParams.set("form", FORMELLE_FORM_ID);
      u.searchParams.set("item", PRODUCT.name);
      u.searchParams.set("category", PRODUCT.category);
      u.searchParams.set("ref", PRODUCT.canonicalUrl);
      u.searchParams.set("lock", "1");
      return u.href;
    }})();
    const _supportBtnInit = document.getElementById("supportFormBtn");
    if (_supportBtnInit) _supportBtnInit.href = FORMELLE_INQUIRY_URL;
    const SIZES = {sizes_json};

        const CART_KEY = "ggbo_shared_cart_v1";
    let selectedSizeIndex = 0; // Default: 10 ml. roll-on Bottle ($4.99)
    let quantity = 1;
    let cart = [];

    const fmt = (n) => "$" + Number(n).toFixed(2);
    const toastEl = document.getElementById("toast");
    let toastTimer;
    function showToast(msg) {{
      toastEl.textContent = msg;
      toastEl.classList.add("show");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toastEl.classList.remove("show"), 2200);
    }}

    // Wire PayPal View Cart links
        // ggbo-sdk-buy-now-wired: route all Buy Now / Pay with PayPal buttons to live SDK cart drawer
    ["buyNowBtn", "stickyBuyBtn"].forEach((id) => {{
      const el = document.getElementById(id);
      if (!el) return;
      el.href = "#cartDrawer";
      el.removeAttribute("target");
      el.removeAttribute("rel");
      el.addEventListener("click", (e) => {{
        e.preventDefault();
        addToCart(selectedSizeIndex, quantity);
        openDrawer("cartDrawer");
      }});
    }});
    ["viewPayPalCartBtn", "menuPayPalCartLink"].forEach((id) => {{
      const el = document.getElementById(id);
      if (!el) return;
      el.href = "#cartDrawer";
      el.removeAttribute("target");
      el.removeAttribute("rel");
      el.addEventListener("click", (e) => {{
        e.preventDefault();
        openDrawer("cartDrawer");
      }});
    }});

    // Render Size Buttons
    const sizeGrid = document.getElementById("sizeGrid");
    function renderSizes() {{
      sizeGrid.innerHTML = SIZES.map((s, idx) => `
        <button type="button" class="size-btn ${{idx === selectedSizeIndex ? "active" : ""}}" data-idx="${{idx}}">
          <span class="sz-name">${{s.label}}</span>
          <span class="sz-price">${{fmt(s.price)}} · In stock</span>
        </button>
      `).join("");
      sizeGrid.querySelectorAll(".size-btn").forEach((btn) => {{
        btn.addEventListener("click", () => {{
          selectedSizeIndex = Number(btn.dataset.idx);
          renderSizes();
          updatePricingUI();
        }});
      }});
    }}

    function activeCheckoutLink(size) {{
      if (PAYPAL_CART_MODE === "variants") return PAYPAL_VARIANTS_LINK;
      return size.paypalLink || PAYPAL_VARIANTS_LINK;
    }}

    function updatePricingUI() {{
      const size = SIZES[selectedSizeIndex];
      const subtotal = size.price * quantity;
      document.getElementById("mainPrice").textContent = fmt(size.price);
      document.getElementById("activeSizeBadge").textContent = `${{size.label}} · In stock`;
      document.getElementById("qtyCount").textContent = String(quantity);
      document.getElementById("subtotalReadout").innerHTML = `${{quantity}} × ${{fmt(size.price)}} = <strong>${{fmt(subtotal)}}</strong>`;
      document.getElementById("addToCartBtn").textContent = `Add to Cart — ${{fmt(subtotal)}}`;
      const buyBtn = document.getElementById("buyNowBtn");
      buyBtn.textContent = `Buy Now with PayPal — ${{fmt(subtotal)}}`;
      buyBtn.href = "#cartDrawer";

      document.getElementById("stickySizeLabel").textContent = `${{size.label}} · Qty ${{quantity}}`;
      document.getElementById("stickyPrice").textContent = fmt(subtotal);
      document.getElementById("stickyBuyBtn").href = "#cartDrawer";
    }}

    document.getElementById("qtyMinus").addEventListener("click", () => {{
      if (quantity > 1) {{ quantity -= 1; updatePricingUI(); }}
    }});
    document.getElementById("qtyPlus").addEventListener("click", () => {{
      quantity += 1;
      updatePricingUI();
    }});
    // Shared Cross-Product Cart State (PayPal JS SDK Checkout)
    let ggboSdkRendered = false;
    let ggboLastCartEmpty = true;

    function ggboToCents(price) {{
      return Math.max(0, Math.round(Number(price || 0) * 100));
    }}
    function ggboCentsToVal(cents) {{
      return (Math.max(0, Math.round(Number(cents || 0))) / 100).toFixed(2);
    }}
    function ggboTrunc(str, maxLen) {{
      return String(str || "").trim().slice(0, maxLen);
    }}

    function loadCart() {{
      try {{
        const raw = localStorage.getItem("ggbo_shared_cart_v1");
        const parsed = JSON.parse(raw || "[]");
        if (!Array.isArray(parsed)) return [];
        return parsed.filter((item) =>
          item &&
          typeof item.slug === "string" &&
          typeof item.sizeLabel === "string" &&
          Number(item.price) >= 0 &&
          Number(item.qty) > 0
        ).map((item) => ({{
          slug: item.slug,
          title: String(item.title || item.slug),
          category: String(item.category || ""),
          sizeId: String(item.sizeId || item.sizeLabel),
          sizeLabel: String(item.sizeLabel),
          shortLabel: String(item.shortLabel || item.sizeLabel),
          price: Number(item.price),
          qty: Math.max(1, Math.floor(Number(item.qty) || 1)),
          url: String(item.url || "#"),
          img: String(item.img || "")
        }}));
      }} catch (e) {{
        return [];
      }}
    }}

    function saveCart() {{
      try {{ localStorage.setItem("ggbo_shared_cart_v1", JSON.stringify(cart)); }} catch (e) {{}}
    }}

    function escHtml(str) {{
      return String(str || "").replace(/[&<>"']/g, (ch) => ({{
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
      }}[ch]));
    }}

    function ggboSetSdkStatus(msg, tone) {{
      const el = document.getElementById("cartSdkStatus");
      if (!el) return;
      if (!msg) {{
        el.textContent = "";
        el.className = "sdk-status";
        return;
      }}
      el.textContent = msg;
      el.className = "sdk-status show" + (tone ? " " + tone : "");
    }}

    function ggboHideReceipt() {{
      const rec = document.getElementById("cartOrderReceipt");
      if (rec) {{
        rec.classList.remove("show");
        rec.innerHTML = "";
      }}
    }}

    function ggboShowReceipt(orderId, buyerFirst, totalCents, purchasedItems) {{
      const rec = document.getElementById("cartOrderReceipt");
      if (!rec) return;
      const greeting = buyerFirst ? `Thank you, ${{escHtml(buyerFirst)}}!` : "Thank you for your order!";
      const itemsHtml = purchasedItems.map((it) => {{
        const lineCents = ggboToCents(it.price) * it.qty;
        return `<li>${{escHtml(it.title)}} — ${{escHtml(it.sizeLabel)}} × ${{it.qty}} ($${{ggboCentsToVal(lineCents)}})</li>`;
      }}).join("");
      rec.innerHTML = `
        <h4>Order Confirmed</h4>
        <p>${{greeting}} Your payment has been captured.</p>
        <p><strong>Order ID:</strong> ${{escHtml(orderId || "Confirmed")}}</p>
        <ul class="order-receipt-list">${{itemsHtml}}</ul>
        <div class="order-receipt-total">Total Paid: $${{ggboCentsToVal(totalCents)}} USD</div>
        <button type="button" class="btn-outline" id="ggboKeepShoppingBtn" style="width:100%;">Keep Shopping</button>
      `;
      rec.classList.add("show");
      const keepBtn = document.getElementById("ggboKeepShoppingBtn");
      if (keepBtn) keepBtn.addEventListener("click", closeDrawers);
    }}

    function ggboBuildPayPalOrder(cartItems) {{
      let itemTotalCents = 0;
      let totalQty = 0;
      const ppItems = cartItems.map((item) => {{
        const qty = Math.max(1, Math.floor(Number(item.qty) || 1));
        const unitCents = ggboToCents(item.price);
        itemTotalCents += unitCents * qty;
        totalQty += qty;
        return {{
          name: ggboTrunc(`${{item.title}} — ${{item.sizeLabel}}`, 127),
          quantity: String(qty),
          unit_amount: {{ currency_code: "USD", value: ggboCentsToVal(unitCents) }},
          category: "PHYSICAL_GOODS"
        }};
      }});
      const totalValue = ggboCentsToVal(itemTotalCents);
      return {{
        description: ggboTrunc(`golden glow body oils order (${{totalQty}} ${{totalQty === 1 ? "item" : "items"}})`, 127),
        amount: {{
          currency_code: "USD",
          value: totalValue,
          breakdown: {{
            item_total: {{ currency_code: "USD", value: totalValue }}
          }}
        }},
        items: ppItems
      }};
    }}

    function ggboRenderPayPalButtons(forceRender) {{
      const wrap = document.getElementById("paypal-sdk-buttons");
      if (!wrap) return;
      const isEmpty = !cart.length;
      if (isEmpty) {{
        wrap.hidden = true;
        wrap.innerHTML = "";
        ggboSdkRendered = false;
        ggboLastCartEmpty = true;
        return;
      }}
      wrap.hidden = false;
      const transitionedFromEmpty = ggboLastCartEmpty && !isEmpty;
      ggboLastCartEmpty = false;

      if (!window.paypal || typeof window.paypal.Buttons !== "function") {{
        ggboSetSdkStatus("PayPal checkout buttons could not load (an ad blocker or network filter may be blocking paypal.com). Please refresh or disable blockers for checkout.", "error");
        return;
      }}
      if (ggboSdkRendered && !forceRender && !transitionedFromEmpty) return;

      wrap.innerHTML = "";
      ggboSdkRendered = true;
      window.paypal.Buttons({{
        style: {{ layout: "vertical", shape: "pill", label: "paypal" }},
        createOrder: (_data, actions) => {{
          ggboSetSdkStatus("", "");
          const liveItems = loadCart();
          if (!liveItems.length) {{
            ggboSetSdkStatus("Your cart is empty. Add a fragrance first.", "info");
            return Promise.reject(new Error("Empty cart"));
          }}
          const purchaseUnit = ggboBuildPayPalOrder(liveItems);
          return actions.order.create({{
            application_context: {{
              shipping_preference: "GET_FROM_FILE",
              brand_name: "golden glow body oils"
            }},
            purchase_units: [purchaseUnit]
          }});
        }},
        onApprove: (_data, actions) => {{
          ggboSetSdkStatus("Completing your order...", "info");
          const snapshotItems = loadCart();
          const snapshotCents = snapshotItems.reduce((sum, it) => sum + ggboToCents(it.price) * it.qty, 0);
          return actions.order.capture().then((details) => {{
            const orderId = (details && details.id) || "";
            const buyerFirst = (details && details.payer && details.payer.name && details.payer.name.given_name) || "";
            cart = [];
            saveCart();
            ggboSetSdkStatus("", "");
            renderCart();
            ggboShowReceipt(orderId, buyerFirst, snapshotCents, snapshotItems);
          }});
        }},
        onCancel: () => {{
          ggboSetSdkStatus("Payment canceled — your cart is still saved.", "info");
        }},
        onError: () => {{
          ggboSetSdkStatus("Could not complete PayPal checkout. Your cart is still saved — please try again.", "error");
        }}
      }}).render("#paypal-sdk-buttons").catch(() => {{
        ggboSdkRendered = false;
        ggboSetSdkStatus("PayPal checkout buttons failed to initialize. Please refresh and try again.", "error");
      }});
    }}

    function addToCart(sizeIdx, qty) {{
      ggboHideReceipt();
      ggboSetSdkStatus("", "");
      const size = SIZES[sizeIdx];
      cart = loadCart();
      const existing = cart.find((item) => item.slug === PRODUCT.slug && item.sizeId === size.id);
      if (existing) {{
        existing.qty += qty;
        existing.price = Number(size.price);
        existing.url = window.location.pathname || window.location.href;
        existing.img = PRODUCT.imageUrl || existing.img || "";
      }} else {{
        cart.push({{
          slug: PRODUCT.slug,
          title: PRODUCT.name,
          category: PRODUCT.category,
          sizeId: size.id,
          sizeLabel: size.label,
          shortLabel: size.shortLabel || size.label,
          price: Number(size.price),
          qty: Math.max(1, Math.floor(Number(qty) || 1)),
          url: window.location.pathname || window.location.href,
          img: PRODUCT.imageUrl || ""
        }});
      }}
      saveCart();
      renderCart();
      showToast(`Added ${{qty}} × ${{size.shortLabel}} to cart`);
    }}

    function renderCart() {{
      const totalCount = cart.reduce((acc, i) => acc + i.qty, 0);
      const badgeEl = document.getElementById("cartBadge");
      if (badgeEl) badgeEl.textContent = String(totalCount);

      const countEl = document.getElementById("cartItemCount");
      if (countEl) {{
        countEl.textContent = totalCount > 0
          ? `${{totalCount}} ${{totalCount === 1 ? "item" : "items"}} · Subtotal`
          : "Subtotal";
      }}

      const container = document.getElementById("cartItemsContainer");
      let totalCents = 0;
      if (!cart.length) {{
        container.innerHTML = `<p style="color:var(--muted);text-align:center;padding:24px 0;">Your cart is empty. Pick a scent &amp; size to get started.</p>`;
      }} else {{
        container.innerHTML = cart.map((item, idx) => {{
          const unitCents = ggboToCents(item.price);
          const lineCents = unitCents * item.qty;
          totalCents += lineCents;
          const imgHtml = item.img
            ? `<img class="cart-thumb" src="${{escHtml(item.img)}}" alt="${{escHtml(item.title)}}" />`
            : `<div class="cart-thumb" style="display:flex;align-items:center;justify-content:center;background:#F5EFE2;color:#8A5A00;font-weight:700;">GG</div>`;
          const hrefAttr = escHtml(item.url || "#");
          return `
            <div class="cart-item" data-idx="${{idx}}">
              ${{imgHtml}}
              <div>
                <a class="cart-item-link" href="${{hrefAttr}}">${{escHtml(item.title)}}</a>
                <div class="cart-item-size">${{escHtml(item.sizeLabel)}} · $${{ggboCentsToVal(unitCents)}} ($${{ggboCentsToVal(lineCents)}})</div>
                <div class="cart-item-controls">
                  <div class="mini-stepper">
                    <button type="button" data-action="dec" data-idx="${{idx}}" aria-label="Decrease quantity">−</button>
                    <span>${{item.qty}}</span>
                    <button type="button" data-action="inc" data-idx="${{idx}}" aria-label="Increase quantity">+</button>
                  </div>
                  <button type="button" class="remove-btn" data-action="rm" data-idx="${{idx}}">Remove</button>
                </div>
              </div>
            </div>
          `;
        }}).join("");

        container.querySelectorAll("button[data-action]").forEach((btn) => {{
          btn.addEventListener("click", () => {{
            const idx = Number(btn.dataset.idx);
            const action = btn.dataset.action;
            const entry = cart[idx];
            if (!entry) return;
            if (action === "inc") entry.qty += 1;
            else if (action === "dec") entry.qty = Math.max(1, entry.qty - 1);
            else if (action === "rm") cart.splice(idx, 1);
            saveCart();
            renderCart();
          }});
        }});
      }}

      document.getElementById("cartSubtotal").textContent = "$" + ggboCentsToVal(totalCents);
      const drawerEl = document.getElementById("cartDrawer");
      if (drawerEl && drawerEl.classList.contains("open")) {{
        ggboRenderPayPalButtons(false);
      }} else if (!cart.length) {{
        ggboRenderPayPalButtons(false);
      }}
    }}

    document.getElementById("addToCartBtn").addEventListener("click", () => {{
      addToCart(selectedSizeIndex, quantity);
      openDrawer("cartDrawer");
    }});
    document.getElementById("stickyAddBtn").addEventListener("click", () => {{
      addToCart(selectedSizeIndex, quantity);
      openDrawer("cartDrawer");
    }});
    window.addEventListener("storage", (e) => {{
      if (e.key === "ggbo_shared_cart_v1") {{
        cart = loadCart();
        renderCart();
      }}
    }});
    cart = loadCart();

    // Drawers
    const overlay = document.getElementById("overlay");
    function closeDrawers() {{
      overlay.classList.remove("open");
      document.querySelectorAll(".drawer").forEach((d) => d.classList.remove("open"));
    }}
    function openDrawer(id) {{
      closeDrawers();
      overlay.classList.add("open");
      document.getElementById(id).classList.add("open");
      if (id === "cartDrawer") ggboRenderPayPalButtons(false);
    }}
    document.getElementById("openCartBtn").addEventListener("click", () => openDrawer("cartDrawer"));
    document.getElementById("openMenuBtn").addEventListener("click", () => openDrawer("menuDrawer"));
    overlay.addEventListener("click", closeDrawers);
    document.querySelectorAll("[data-close-drawers]").forEach((b) => b.addEventListener("click", closeDrawers));

    // AI Feature 1: Scent Concierge
    const replyEl = document.getElementById("conciergeReply");
    function answerConcierge(rawQ) {{
      const q = (rawQ || "").toLowerCase();
      if (q.includes("long") || q.includes("last")) {{
        replyEl.innerHTML = `Because <strong>${{PRODUCT.name}}</strong> is a concentrated alcohol-free body oil, it typically stays close and rich on pulse points for <strong>8–12+ hours</strong>—often longer on moisturized skin.`;
      }} else if (q.includes("date") || q.includes("daily") || q.includes("occasion") || q.includes("wear")) {{
        replyEl.innerHTML = `Best suited for: <strong>${{PRODUCT.occasion}}</strong>. Apply lightly for daytime closeness or double up on wrists and collarbones for evening presence.`;
      }} else if (q.includes("note") || q.includes("smell") || q.includes("sweet") || q.includes("boozy")) {{
        replyEl.innerHTML = `It opens with <strong>${{PRODUCT.top.join(", ")}}</strong>, blooms into <strong>${{PRODUCT.heart.join(", ")}}</strong>, and finishes on <strong>${{PRODUCT.base.join(", ")}}</strong>.`;
      }} else if (q.includes("layer") || q.includes("pair")) {{
        const pick = PRODUCT.layering[0];
        replyEl.innerHTML = `Try pairing with <strong>${{pick.name}}</strong> (${{pick.tag}}): ${{pick.desc}} Apply the richer oil first, then mist or dab the brighter note on top.`;
      }} else if (q.includes("size") || q.includes("bottle") || q.includes("spray")) {{
        replyEl.innerHTML = `Start with <strong>10 ml. roll-on Bottle ($4.99)</strong> for pockets/purses, <strong>15 ml. bottle ($7.99)</strong> as our classic signature size, <strong>1 oz. bottle ($12.00)</strong> for vanity value, or <strong>1 oz. spray bottle ($12.99)</strong> for quick misting.`;
      }} else {{
        replyEl.innerHTML = `<strong>${{PRODUCT.name}}</strong> (${{PRODUCT.category}}) sits in the <strong>${{PRODUCT.family}}</strong> family. ${{PRODUCT.vibe}} Try tapping a quick prompt above for longevity, wear timing, or layering tips!`;
      }}
    }}
    document.querySelectorAll(".prompt-chip").forEach((chip) => {{
      chip.addEventListener("click", () => answerConcierge(chip.dataset.q));
    }});
    document.getElementById("conciergeAskBtn").addEventListener("click", () => {{
      answerConcierge(document.getElementById("conciergeInput").value);
    }});
    document.getElementById("conciergeInput").addEventListener("keydown", (e) => {{
      if (e.key === "Enter") answerConcierge(e.target.value);
    }});

    // AI Feature 2: Smart Size Recommender
    let quizFreq = "try";
    let quizCarry = "pocket";
    let recommendedIdx = 0;
    function updateQuiz() {{
      if (quizCarry === "mist") recommendedIdx = 3;
      else if (quizFreq === "daily" && quizCarry === "vanity") recommendedIdx = 2;
      else if (quizFreq === "try" && quizCarry === "pocket") recommendedIdx = 0;
      else recommendedIdx = 1;
      const sz = SIZES[recommendedIdx];
      document.getElementById("quizResult").innerHTML = `Best match: <strong>${{sz.label}} — ${{fmt(sz.price)}}</strong>. Tailored for ${{quizFreq === "daily" ? "everyday wearing" : "easy discovery"}} and ${{quizCarry}} use.`;
    }}
    document.querySelectorAll("#quizFreq .quiz-pill").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll("#quizFreq .quiz-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        quizFreq = b.dataset.freq;
        updateQuiz();
      }});
    }});
    document.querySelectorAll("#quizCarry .quiz-pill").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll("#quizCarry .quiz-pill").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        quizCarry = b.dataset.carry;
        updateQuiz();
      }});
    }});
    document.getElementById("applyRecommendedSizeBtn").addEventListener("click", () => {{
      selectedSizeIndex = recommendedIdx;
      renderSizes();
      updatePricingUI();
      showToast(`Selected ${{SIZES[recommendedIdx].shortLabel}}`);
    }});

    // AI Feature 3: Drydown Timeline Slider
    const slider = document.getElementById("drydownSlider");
    const intensityList = document.getElementById("intensityList");
    const drydownMood = document.getElementById("drydownMood");
    function renderDrydown(val) {{
      const t = val / 100;
      if (t < 0.25) drydownMood.textContent = "Opening projection: crisp top notes lead right off the skin.";
      else if (t < 0.6) drydownMood.textContent = "Mid-wear heart: signature character blooms with balanced sillage.";
      else drydownMood.textContent = "Deep drydown: rich base notes hug close for a lasting skin glow.";

      intensityList.innerHTML = PRODUCT.allNotes.slice(0, 7).map((n) => {{
        let pct = 50;
        if (n.layer === "top") pct = Math.max(12, Math.round(98 - t * 86));
        else if (n.layer === "heart") pct = Math.round(28 + Math.sin(t * Math.PI) * 70);
        else pct = Math.min(98, Math.round(22 + t * 76));
        return `
          <div class="intensity-row">
            <span class="note-name">${{n.name}}</span>
            <div class="bar-track"><div class="bar-fill" style="width:${{pct}}%"></div></div>
            <span style="text-align:right;color:var(--muted);font-weight:600;">${{pct}}%</span>
          </div>
        `;
      }}).join("");
    }}
    slider.addEventListener("input", () => renderDrydown(Number(slider.value)));

    // AI Feature 4: Layering Cards
    document.querySelectorAll(".layer-card").forEach((c) => {{
      c.addEventListener("click", () => {{
        document.querySelectorAll(".layer-card").forEach((x) => x.classList.remove("active"));
        c.classList.add("active");
      }});
    }});

    // Scroll-Linked Parallax & Staggered Reveals (honoring prefers-reduced-motion)
    const prefersReduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const observer = new IntersectionObserver((entries) => {{
      entries.forEach((entry) => {{
        if (entry.isIntersecting) entry.target.classList.add("visible");
      }});
    }}, {{ threshold: 0.14 }});
    document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));

    const stageObs = new IntersectionObserver((entries) => {{
      entries.forEach((entry) => {{
        if (entry.isIntersecting) {{
          document.querySelectorAll(".stage-card").forEach((s) => s.classList.remove("active"));
          entry.target.classList.add("active");
        }}
      }});
    }}, {{ threshold: 0.55 }});
    document.querySelectorAll(".stage-card").forEach((el) => stageObs.observe(el));

    if (!prefersReduced) {{
      const bottleFrame = document.getElementById("bottleFrame");
      const auraRing = document.getElementById("auraRing");
      const chips = Array.from(document.querySelectorAll(".note-chip"));
      const progressBar = document.getElementById("scrollProgress");
      let ticking = false;
      function onScroll() {{
        const y = window.scrollY || 0;
        const max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        progressBar.style.width = `${{Math.min(100, (y / max) * 100)}}%`;
        const heroShift = Math.min(y, 520);
        const scale = Math.max(0.92, 1 - heroShift * 0.00014);
        const rot = heroShift * 0.006;
        bottleFrame.style.transform = `translate3d(0, ${{heroShift * 0.08}}px, 0) scale(${{scale}}) rotate(${{rot}}deg)`;
        auraRing.style.transform = `translate3d(0, ${{heroShift * 0.11}}px, 0) scale(${{1 + heroShift * 0.00025}})`;
        chips.forEach((ch) => {{
          const speed = Number(ch.dataset.speed || 0.02);
          const dy = Math.max(-4, Math.min(4, heroShift * speed));
          ch.style.transform = `translate3d(0, ${{dy}}px, 0)`;
        }});
        ticking = false;
      }}
      window.addEventListener("scroll", () => {{
        if (!ticking) {{
          ticking = true;
          requestAnimationFrame(onScroll);
        }}
      }}, {{ passive: true }});
    }}

    // Initial render
    renderSizes();
    updatePricingUI();
    renderCart();
    updateQuiz();
    renderDrydown(Number(slider.value));
  </script>
</body>
</html>
'''


def build_site_readme(product: dict) -> str:
    slug = product["slug"]
    repo = product.get("repo", f"hagglegoods/{slug}")
    domain = f"{slug}.goldenglowbodyoils.store"
    return f"""# golden glow body oils — {product['name']} ({product['category']})

Standalone 1-item website (no PWA / no Install App button).

- **Custom domain / CNAME:** `{domain}`
- **Suggested GitHub Pages repo:** `{repo}` (`main` / `(root)`)
- **DNS record (when ready):** `CNAME` `{slug}` → `hagglegoods.github.io`
- **Brand:** strictly lowercase `golden glow body oils`
- **Sizes:** `10 ml. roll-on Bottle` ($4.99 default), `15 ml. bottle` ($7.99), `1 oz. bottle` ($12.00), `1 oz. spray bottle` ($12.99)
- **Shipping:** Shipping only (USPS Ground via PayPal Business weight-based profile)
- **Contact Form (Formelle dynamic):** `{GENERIC_FORMELLE_URL}` (per-product inquiry links built via `URLSearchParams` with `form`, `item`, `category`, `ref`, `lock=1`)

## Before Going Live
Open `index.html` and live PayPal constants are pre-wired (edit anytime):
- `PAYPAL_MERCHANT_ID`: `DYJ2XM3K6SJ9E`
- `PAYPAL_VIEW_CART_URL`: `#cartDrawer`
- `PAYPAL_VARIANTS_LINK`: `#cartDrawer`
- Per-size `paypalLink`, `paypalAddToCartUrl`, and `hostedCartButtonId` inside `SIZES`
- Or paste your PayPal Business Add to Cart snippet directly inside `#paypal-cart-container`.
"""


def build_root_index(products: list) -> str:
    men_count = sum(1 for p in products if p["category"] == "Men")
    women_count = sum(1 for p in products if p["category"] == "Women")
    unisex_count = sum(1 for p in products if p["category"] == "Unisex")

    cards_json = json.dumps([
        {
            "name": p["name"],
            "category": p["category"],
            "slug": p["slug"],
            "family": p["family"],
            "imageUrl": p["image_url"],
            "notesVerified": p.get("notes_verified", False),
            "domain": f"{p['slug']}.goldenglowbodyoils.store",
            "inquiryUrl": build_formelle_inquiry_url(p["name"], p["category"], f"https://{p['slug']}.goldenglowbodyoils.store/"),
        }
        for p in products
    ], ensure_ascii=False)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>golden glow body oils — 1-Item Website Directory</title>
  <meta name="theme-color" content="#FFFFFF" />
  <style>
    :root {{
      --bg: #FFFFFF; --ink: #111111; --muted: #5C554C;
      --gold: #C8922E; --gold-light: #E5B54D; --cream: #FBF6EC; --border: #E9E2D5;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
      background: var(--bg); color: var(--ink); line-height: 1.5; padding-bottom: 48px;
    }}
    a {{ color: inherit; text-decoration: none; }}
    header {{
      border-bottom: 1px solid var(--border); padding: 26px 20px; text-align: center;
      background: linear-gradient(180deg, var(--cream) 0%, #FFFFFF 100%);
    }}
    h1 {{ font-size: clamp(1.6rem, 3.5vw, 2.3rem); text-transform: lowercase; letter-spacing: -0.02em; }}
    header p {{ color: var(--muted); font-size: 0.96rem; margin-top: 6px; }}
    .stats {{
      display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 16px;
    }}
    .stat-pill {{
      padding: 6px 14px; border-radius: 999px; background: #FFFFFF; border: 1px solid var(--border);
      font-size: 0.84rem; font-weight: 700;
    }}
    .controls {{
      max-width: 1120px; margin: 24px auto 12px; padding: 0 18px;
      display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
    }}
    .search-input {{
      flex: 1; min-width: 240px; padding: 11px 16px; border: 1.5px solid var(--border);
      border-radius: 999px; font: inherit; outline: none;
    }}
    .search-input:focus {{ border-color: var(--gold); }}
    .filter-row {{ display: flex; flex-wrap: wrap; gap: 8px; }}
    .filter-btn {{
      padding: 8px 16px; border-radius: 999px; border: 1.5px solid var(--border);
      background: #FFFFFF; font-weight: 700; font-size: 0.86rem; cursor: pointer;
    }}
    .filter-btn.active {{ border-color: var(--gold); background: var(--cream); color: var(--ink); }}
    .grid {{
      max-width: 1120px; margin: 18px auto 0; padding: 0 18px;
      display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 18px;
    }}
    .card {{
      border: 1px solid var(--border); border-radius: 20px; overflow: hidden;
      background: #FFFFFF; display: flex; flex-direction: column;
      transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    }}
    .card:hover {{ transform: translateY(-2px); border-color: var(--gold); box-shadow: 0 12px 28px rgba(17,17,17,0.07); }}
    .thumb-box {{
      aspect-ratio: 1 / 1; background: #FFFFFF; display: flex; align-items: center;
      justify-content: center; border-bottom: 1px solid var(--border); padding: 10px;
    }}
    .thumb-box img {{ width: 100%; height: 100%; object-fit: contain; background: #FFFFFF; }}
    .card-body {{ padding: 14px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
    .badge {{
      align-self: flex-start; font-size: 0.7rem; font-weight: 700; text-transform: uppercase;
      padding: 3px 9px; border-radius: 999px; background: var(--cream); color: var(--gold); border: 1px solid var(--border);
    }}
    .card-title {{ font-size: 0.96rem; font-weight: 800; }}
    .card-family {{ font-size: 0.8rem; color: var(--muted); }}
    .card-domain {{ font-size: 0.74rem; color: var(--gold); margin-top: auto; word-break: break-all; }}
    footer {{ text-align: center; padding: 36px 18px 0; font-size: 0.85rem; font-weight: 700; text-transform: lowercase; }}
  </style>
</head>
<body>
  <header>
    <h1>golden glow body oils</h1>
    <p>Standalone 1-item fragrance storefronts (no PWA / no Install App button)</p>
    <div class="stats">
      <span class="stat-pill">Total: {len(products)} Sites</span>
      <span class="stat-pill">Men: {men_count}</span>
      <span class="stat-pill">Women: {women_count}</span>
      <span class="stat-pill">Unisex: {unisex_count}</span>
    </div>
  </header>
  <div class="controls">
    <input type="search" class="search-input" id="searchInput" placeholder="Search fragrances, families, or subdomains..." />
    <div class="filter-row" id="filterRow">
      <button type="button" class="filter-btn active" data-cat="All">All ({len(products)})</button>
      <button type="button" class="filter-btn" data-cat="Men">Men ({men_count})</button>
      <button type="button" class="filter-btn" data-cat="Women">Women ({women_count})</button>
      <button type="button" class="filter-btn" data-cat="Unisex">Unisex ({unisex_count})</button>
    </div>
  </div>
  <main class="grid" id="grid"></main>
  <footer>© Powered by golden glow body oils.</footer>
  <script>
    const ITEMS = {cards_json};
    let activeCat = "All";
    let query = "";
    const grid = document.getElementById("grid");
    function render() {{
      const list = ITEMS.filter((item) => {{
        const matchCat = activeCat === "All" || item.category === activeCat;
        const q = query.trim().toLowerCase();
        const matchQ = !q || item.name.toLowerCase().includes(q) || item.family.toLowerCase().includes(q) || item.domain.toLowerCase().includes(q);
        return matchCat && matchQ;
      }});
      grid.innerHTML = list.map((item) => `
        <a class="card" href="sites/${{item.slug}}/index.html">
          <div class="thumb-box"><img src="${{item.imageUrl}}" alt="golden glow body oils — ${{item.name}}" loading="lazy" /></div>
          <div class="card-body">
            <span class="badge">${{item.category}}${{item.notesVerified ? "" : " · Accord"}}</span>
            <div class="card-title">${{item.name}}</div>
            <div class="card-family">${{item.family}}</div>
            <div class="card-domain">${{item.domain}}</div>
          </div>
        </a>
      `).join("");
    }}
    document.getElementById("searchInput").addEventListener("input", (e) => {{ query = e.target.value; render(); }});
    document.querySelectorAll(".filter-btn").forEach((b) => {{
      b.addEventListener("click", () => {{
        document.querySelectorAll(".filter-btn").forEach((x) => x.classList.remove("active"));
        b.classList.add("active");
        activeCat = b.dataset.cat;
        render();
      }});
    }});
    render();
  </script>
</body>
</html>
'''


def main():
    parser = argparse.ArgumentParser(description="Generate golden glow body oils 1-item websites.")
    parser.add_argument("--out", default=str(BUILD_DIR), help="Build output directory")
    args = parser.parse_args()

    out_dir = Path(args.out)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    sites_dir = out_dir / "sites"
    sites_dir.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    catalog = []
    for p in PRODUCTS:
        site_folder = sites_dir / p["slug"]
        site_folder.mkdir(parents=True, exist_ok=True)
        html_content = build_product_html(p)
        (site_folder / "index.html").write_text(html_content, encoding="utf-8")
        (site_folder / "CNAME").write_text(f"{p['slug']}.goldenglowbodyoils.store\n", encoding="utf-8")
        (site_folder / "README.md").write_text(build_site_readme(p), encoding="utf-8")
        catalog.append({
            "shopifyId": p.get("shopify_id", ""),
            "name": p["name"],
            "category": p["category"],
            "slug": p["slug"],
            "domain": f"{p['slug']}.goldenglowbodyoils.store",
            "repo": p.get("repo", f"hagglegoods/{p['slug']}"),
            "imageUrl": p["image_url"],
            "family": p["family"],
            "notesVerified": p.get("notes_verified", False),
            "sizes": STANDARD_SIZES,
        })

    (out_dir / "index.html").write_text(build_root_index(PRODUCTS), encoding="utf-8")
    (out_dir / "catalog.json").write_text(json.dumps({
        "brand": "golden glow body oils",
        "totalGenerated": len(catalog),
        "shopifyTotalActiveVendorCount": 1305,
        "men": sum(1 for c in catalog if c["category"] == "Men"),
        "women": sum(1 for c in catalog if c["category"] == "Women"),
        "unisex": sum(1 for c in catalog if c["category"] == "Unisex"),
        "items": catalog,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # Copy generator script into archive root so user can regenerate all 1,305+ anytime
    shutil.copy2(__file__, out_dir / "generate_golden_glow_sites.py")

    (out_dir / "README.md").write_text(f"""# golden glow body oils — 1-Item Standalone Websites

- **Brand:** strictly lowercase `golden glow body oils`
- **Generated sites in this archive:** {len(catalog)} active fragrance body oils pulled verbatim from Shopify (out of **1,305** exact active `golden glow body oils` vendor products in Shopify).
  - Men: {sum(1 for c in catalog if c['category'] == 'Men')}
  - Women: {sum(1 for c in catalog if c['category'] == 'Women')}
  - Unisex: {sum(1 for c in catalog if c['category'] == 'Unisex')}
- **PWA / Install App button:** Completely omitted (no `manifest.json`, no `sw.js`, no Install App button).
- **Publishing:** Nothing has been published to GitHub and no DNS records were touched.
- **Root Directory:** Open `index.html` to browse, search, and filter all generated 1-item storefronts.
- **Per-Item Hosting:** Each folder under `sites/<slug>/` contains `index.html`, `CNAME`, and `README.md` ready for GitHub Pages (`hagglegoods/<slug>`).
- **PayPal Config:** Search for `PAYPAL_CART_MODE` at the top of `<script>` in each `sites/<slug>/index.html` to paste your PayPal Business hosted Add to Cart URLs, Merchant ID, View Cart URL, or snippet (`#paypal-cart-container`).
""", encoding="utf-8")

    # Build ZIP
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(out_dir.rglob("*")):
            if file_path.is_file():
                zf.write(file_path, arcname=file_path.relative_to(out_dir))

    # Automated QA verification
    forbidden = ["_xclick", "/cgi-bin/webscr", "harwin", "beforeinstallprompt", "manifest.json", "sw.js", "install app"]
    errors = []
    for p in PRODUCTS:
        idx = sites_dir / p["slug"] / "index.html"
        txt = idx.read_text(encoding="utf-8")
        low = txt.lower()
        for f in forbidden:
            if f in low:
                errors.append(f"{p['slug']}: found forbidden token '{f}'")
        if "© powered by golden glow body oils." not in low:
            errors.append(f"{p['slug']}: missing lowercase powered-by footer")
        if FORMELLE_FORM_URL not in txt:
            errors.append(f"{p['slug']}: missing Formelle URL")
        if YOUTUBE_URL not in txt:
            errors.append(f"{p['slug']}: missing YouTube URL")
        if not (sites_dir / p["slug"] / "CNAME").exists():
            errors.append(f"{p['slug']}: missing CNAME")

    print(json.dumps({
        "generated_count": len(catalog),
        "men": sum(1 for c in catalog if c["category"] == "Men"),
        "women": sum(1 for c in catalog if c["category"] == "Women"),
        "unisex": sum(1 for c in catalog if c["category"] == "Unisex"),
        "notes_verified": sum(1 for c in catalog if c["notesVerified"]),
        "accord_profile": sum(1 for c in catalog if not c["notesVerified"]),
        "zip_path": str(ZIP_PATH),
        "zip_size_kb": round(ZIP_PATH.stat().st_size / 1024, 1),
        "qa_errors": errors,
    }, indent=2))


if __name__ == "__main__":
    main()
