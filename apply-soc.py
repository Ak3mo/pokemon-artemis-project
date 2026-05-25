from pathlib import Path

POKEMON_C = Path("src/pokemon.c")

text = POKEMON_C.read_text()

backup = POKEMON_C.with_suffix(".c.bak")
backup.write_text(text)

# 1. Add non-chainable shiny odds define.
define = "#define ARTEMIS_NON_CHAINABLE_SHINY_ODDS 1024\n"

if "ARTEMIS_NON_CHAINABLE_SHINY_ODDS" not in text:
    marker = "#define FRIENDSHIP_EVO_THRESHOLD"
    text = text.replace(marker, define + marker)

# 2. Add eligibility prototype.
prototype = "static bool32 IsCatchChainEligible(void);\n"

if prototype not in text:
    marker = "static u16 GetCatchChainShinyDenominator(u16 species);\n"
    text = text.replace(marker, prototype + marker)

# 3. Add eligibility function before GetCatchChainShinyDenominator.
function = """static bool32 IsCatchChainEligible(void)
{
    return gMain.inBattle && (gBattleTypeFlags & BATTLE_TYPE_WILD);
}

"""

if "static bool32 IsCatchChainEligible(void)\n{" not in text:
    marker = "static u16 GetCatchChainShinyDenominator(u16 species)\n"
    text = text.replace(marker, function + marker)

# 4. Replace OT_ID_PRESET shiny odds.
text = text.replace(
    "isShiny = GET_SHINY_VALUE(value, personality) < SHINY_ODDS;",
    "isShiny = GET_SHINY_VALUE(value, personality) < ARTEMIS_NON_CHAINABLE_SHINY_ODDS;",
    1,
)

# 5. Replace normal reroll block odds with local baseShinyOdds.
old = """        u32 totalRerolls = 0;
        if (CheckBagHasItem(ITEM_SHINY_CHARM, 1))
            totalRerolls += I_SHINY_CHARM_ADDITIONAL_ROLLS;"""

new = """        u32 baseShinyOdds = IsCatchChainEligible() ? SHINY_ODDS : ARTEMIS_NON_CHAINABLE_SHINY_ODDS;
        u32 totalRerolls = 0;
        if (CheckBagHasItem(ITEM_SHINY_CHARM, 1))
            totalRerolls += I_SHINY_CHARM_ADDITIONAL_ROLLS;"""

if "u32 baseShinyOdds = IsCatchChainEligible()" not in text:
    text = text.replace(old, new, 1)

text = text.replace(
    "while (GET_SHINY_VALUE(value, shinyPersonality) >= SHINY_ODDS && totalRerolls > 0)",
    "while (GET_SHINY_VALUE(value, shinyPersonality) >= baseShinyOdds && totalRerolls > 0)",
)

text = text.replace(
    "isShiny = GET_SHINY_VALUE(value, shinyPersonality) < SHINY_ODDS;",
    "isShiny = GET_SHINY_VALUE(value, shinyPersonality) < baseShinyOdds;",
)

POKEMON_C.write_text(text)

print("Done.")
print("Backup created at src/pokemon.c.bak")