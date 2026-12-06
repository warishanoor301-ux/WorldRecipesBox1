# World Recipes Box

An international recipe discovery app built with **Kotlin + Jetpack Compose (Material 3)**,
**MVVM** architecture, and the **Warm Organic** UI/UX theme (solid colors, no gradients,
real food photography).

## Documentation
Full product & technical documentation (PDF): [docs/World_Recipes_Box_Documentation.pdf](docs/World_Recipes_Box_Documentation.pdf). Regenerate with `python docs/build_docs.py` (needs `reportlab`).

## Features (v2.0)
- **13 countries x 30+ famous dishes each (408 dishes)**: Pakistan, India, Turkey, China, Korea, Uzbekistan, Afghanistan, Italy, France, Japan, Thailand, Spain, Mexico
- **12 categories**: Breakfast, Lunch, Dinner, Healthy, Fast Food, Sweets, Ice Cream, Lazy, Street Food, BBQ, Beverages, Traditional
- **Home**: dish of the day, search bar, category shortcuts, country cards with real dish photos, Recently viewed, Random picks (each shows its country)
- **Search**: by name / ingredient, filter by category and country (crash-safe, lazy lists)
- **Category screens**: filters for Difficulty, Cooking time, Country and Sort
- **Country screens**: real signature-dish photo, flag, stats, dishes grouped by category
- **Recipe detail**: real photo, country chip, time, difficulty, calories, ingredients checklist, method, tips, "How to make it healthy", save, share, add to planner
- **Meal Planner** (bottom tab): month calendar, week strip, Breakfast/Lunch/Dinner/Snack slots, auto-plan week; stored in Room
- **Saved** (Room), **Profile** with Dark mode and English/Urdu
- **Brand mascot "Chef Zaiqa"** as launcher icon and in-app identity
- No emojis: Material vector icons only. Two-colour palette: Terracotta #C96F4A + Cream #FFF9F1

## Real photos & data
- Dish photos are loaded from the internet with **Coil** (`AsyncImage`).
- The catalog is auto-generated (13 countries × 12 categories × 10 dishes = 1560 seed recipes)
  using real Unsplash photos.
- For the 9 countries TheMealDB supports (Indian, Italian, Japanese, Chinese, Mexican, French,
  Spanish, Thai, Turkish), the app fetches **live real photos + real ingredients/steps** from
  the free [TheMealDB](https://www.themealdb.com/api.php) API (Home Random, Country Live section,
  and Recipe Detail full lookup). Requires internet; falls back to seed data automatically.

## Tech stack
- Kotlin 1.9.24 · Jetpack Compose 1.6.8 · Material 3
- **Room 2.6.1** — Saved recipes persistence
- **Retrofit 2.11 + Gson** — TheMealDB live API
- **Coil** — image loading · **Navigation Compose** — screens
- **MVVM** — `HomeViewModel` + Composables with `LaunchedEffect` for live data

## How to run
1. Extract the zip. **Important:** open the folder that directly contains
   `settings.gradle`, `build.gradle`, `gradlew` and `app/`.
   Windows often extracts to `Android-Assistant--main\Android-Assistant--main\`,
   so open the **inner** folder, not the outer one.
2. Android Studio → **File → Open** → select that folder → **Trust Project**.
3. Wait for **Gradle sync** to finish (uses the included Gradle 8.9 wrapper; internet needed).
4. Pick the **app** run configuration → ▶️ Run on an emulator or device.

## Project structure
```
app/src/main/java/com/worldrecipes/box/
 ├─ WorldRecipesApp.kt              (Application: inits Room + repository)
 ├─ MainActivity.kt
 ├─ data/
 │   ├─ model/Models.kt
 │   ├─ SampleData.kt               (countries, categories, auto-generated catalog)
 │   ├─ RecipeRepository.kt         (single source: catalog + TheMealDB + Room Saved)
 │   ├─ remote/                     (MealDbApi, MealDbModels, MealMapper)
 │   └─ local/AppDatabase.kt        (Room: SavedRecipeEntity + DAO)
 ├─ viewmodel/SettingsViewModel.kt, HomeViewModel.kt
 ├─ ui/
 │   ├─ theme/Theme.kt
 │   ├─ components/Components.kt
 │   ├─ navigation/AppNavigation.kt
 │   └─ screens/  (Home, Country, Categories, RecipeDetail, Saved, Profile)
mockups/                         (UI/UX screenshots, real-food photos)
UI_UX_DESIGN_WARM_ORGANIC.md     (full design spec)
```
