# 📄 Engineering Specification - Nutrition Assistant (Nutritívni Asistent)

## 1. Project Overview
*   **Project Name & Working Title:** Nutrition Assistant (Nutritívni Asistent)
*   **Version / Date:** v1.0.0 - November 2024
*   **High-Level Goal:** A web-based nutrition tracking application that uses AI-powered image recognition to automatically detect food items from photos and provide detailed nutritional analysis for personal health monitoring.
*   **Core Value Proposition:** Simplifies nutrition tracking by eliminating manual food entry - users can simply photograph their meals to get instant nutritional breakdowns, making healthy eating habits easier to maintain.

## 2. Scope & Requirements
### 2.1 Goals (In-Scope)
*   AI-powered food detection from meal photos using Google Gemini Vision API
*   Automatic nutritional analysis (calories, protein, carbs, fat, fiber) for detected foods
*   Manual meal entry as fallback option when image analysis is disabled
*   Daily and historical nutrition tracking with SQLite database storage
*   Interactive dashboard with charts showing calorie trends and macronutrient distribution
*   Meal history viewer with detailed nutritional breakdowns per meal
*   Meal management (save, view, delete meals)
*   Configurable date ranges for viewing nutrition data
*   Support for meal categorization (Breakfast, Lunch, Dinner, Snack)

### 2.2 Non-Goals (Out-of-Scope)
*   No multi-user authentication or profiles (single-user application)
*   No cloud sync or cross-device data synchronization
*   No real-time collaboration features
*   No meal planning or recipe suggestions
*   No integration with fitness trackers or wearable devices
*   No barcode scanning for packaged foods
*   No social features or meal sharing capabilities
*   No advanced dietary goal tracking or recommendations
*   No export functionality to external nutrition apps

### 2.3 User Personas / Scenarios
*   **Primary User:** Health-conscious individual (25-45 years old) who wants to track their daily nutrition without tedious manual data entry
*   **Scenario:** Sarah takes a photo of her lunch, the app automatically identifies the salad, chicken breast, and bread, provides calorie and macronutrient breakdown, and logs it for daily tracking. She can view her weekly nutrition progress through the interactive dashboard.

## 3. Technical Architecture
### 3.1 Tech Stack & Rationale
*   **Language/Runtime:** Python 3.8+ (chosen for AI/ML library support and rapid prototyping)
*   **Web Framework:** Streamlit 1.28.0+ (chosen for rapid UI development and data visualization capabilities)
*   **AI/ML Services:** Google Gemini API (gemini-2.0-flash for detection, gemini-2.5-pro for nutrition analysis)
*   **Database:** SQLite (chosen for simplicity, no server requirements, and sufficient for single-user data volume)
*   **Data Visualization:** Plotly 5.18.0+ (chosen for interactive charts and integration with Streamlit)
*   **Image Processing:** Pillow 10.0.0+ (chosen for image handling and compatibility)
*   **Data Processing:** Pandas 2.0.0+ (chosen for data manipulation and analysis)
*   **Environment Management:** python-dotenv 1.0.0+ (chosen for secure configuration management)
*   **Rationale:** This stack provides a complete solution for AI-powered web applications with minimal infrastructure overhead, perfect for a single-user nutrition tracking tool.

### 3.2 High-Level Architecture
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Streamlit     │    │   Gemini AI      │    │   SQLite        │
│   Frontend      │◄──►│   Services       │◄──►│   Database      │
│   (app.py)      │    │ (gemini_service) │    │  (database.py)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   UI Components │    │   Image Analysis │    │   Data Models   │
│   - Meal Entry  │    │   - Detection    │    │   - Meals       │
│   - Dashboard   │    │   - Nutrition    │    │   - Food Items  │
│   - History     │    │   - Pipeline     │    │   - Totals      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### 3.3 Project Directory Structure
```text
nutritivniasistent/
  ├── app.py                 # Main Streamlit application
  ├── config.py             # Configuration management
  ├── database.py           # SQLite database operations
  ├── gemini_service.py     # AI service integration
  ├── requirements.txt      # Python dependencies
  ├── .env.example          # Environment configuration template
  ├── .env                  # Local environment variables (gitignored)
  ├── .gitignore            # Git ignore rules
  ├── nutrition.db          # SQLite database file
  ├── __pycache__/          # Python cache directory
  └── env/                  # Virtual environment directory
```

## 4. Data Design (The Domain Model)
*   **Core Entities:** Meal, FoodItem, NutritionData
*   **Database Schema:**
    ```sql
    meals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        meal_type TEXT,  -- Breakfast, Lunch, Dinner, Snack
        image_path TEXT, -- Optional path to uploaded image
        created_at TEXT NOT NULL
    )

    food_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        meal_id INTEGER NOT NULL,
        name TEXT NOT NULL,  -- e.g., "banana", "chicken breast"
        quantity REAL DEFAULT 1,
        unit TEXT DEFAULT 'piece',
        calories REAL DEFAULT 0,
        protein REAL DEFAULT 0,      -- grams
        carbohydrates REAL DEFAULT 0, -- grams
        fat REAL DEFAULT 0,          -- grams
        fiber REAL DEFAULT 0,        -- grams
        position_x REAL,             -- Image position (0-1 scale)
        position_y REAL,             -- Image position (0-1 scale)
        FOREIGN KEY (meal_id) REFERENCES meals(id) ON DELETE CASCADE
    )
    ```
*   **Storage Strategy:** Local SQLite database with automatic schema initialization. Each meal can have multiple food items detected from an image or entered manually. Food items include positioning data for potential UI enhancements.

## 5. Interface Specifications
### Web Application Interface (Streamlit):
*   **Main Navigation:** Three-tab interface
    *   **Add Meal Tab:** File upload, AI analysis, manual data entry, save functionality
    *   **Dashboard Tab:** Date range selection, interactive charts, summary statistics
    *   **History Tab:** Expandable meal list, detailed nutrition breakdown, delete options

*   **Interactive Components:**
    *   **Image Upload:** Drag-and-drop or file browser for meal photos
    *   **AI Analysis:** Trigger button with loading states and progress indicators
    *   **Data Tables:** Sortable, filterable nutrition data displays
    *   **Charts:** Interactive time-series plots and pie charts using Plotly
    *   **Date Pickers:** Range selection for filtering historical data

*   **User Workflows:**
    *   **Meal Entry:** Upload photo → AI detects foods → Review nutrition data → Save meal
    *   **Dashboard:** Select date range → View trends and statistics
    *   **History:** Browse meals → Expand for details → Delete if needed

## 6. Functional Specifications (Module breakdown)
*   **Module A - Configuration Management (config.py):**
    *   Input: Environment variables from .env file
    *   Validation: Type conversion with sensible defaults
    *   Error handling: Graceful fallbacks for missing configurations
    *   Output: Centralized configuration object with API keys, feature flags, and app settings

*   **Module B - Database Layer (database.py):**
    *   Schema initialization with proper foreign key relationships
    *   CRUD operations for meals and food items
    *   Aggregation queries for daily totals and meal summaries
    *   Connection management with Row factory for dict-like access
    *   Error handling for database constraints and connection issues

*   **Module C - AI Service Integration (gemini_service.py):**
    *   Image analysis pipeline using Gemini Vision models
    *   JSON parsing with robust error handling and fallbacks
    *   Food object detection with confidence scoring and positioning
    *   Nutritional data lookup with structured output parsing
    *   Client initialization with API key validation

*   **Module D - Streamlit Application (app.py):**
    *   Three-tab responsive layout with state management
    *   File upload handling with image preview and validation
    *   Real-time AI analysis with loading states and error feedback
    *   Interactive data visualization using Plotly charts
    *   Session state management for temporary data storage
    *   Form validation and user feedback mechanisms

## 7. Development Plan & Milestones
*   **Milestone 1 (Core Infrastructure):** ✅ Complete
    *   Database schema and CRUD operations
    *   Configuration management system
    *   Basic Streamlit UI framework
    *   Environment setup and dependency management

*   **Milestone 2 (AI Integration):** ✅ Complete
    *   Gemini API client setup and authentication
    *   Food detection from images with JSON output
    *   Nutritional analysis integration
    *   Error handling for AI service failures

*   **Milestone 3 (User Interface):** ✅ Complete
    *   Complete three-tab interface implementation
    *   Interactive dashboard with charts and statistics
    *   Meal history with expandable details
    *   File upload and image preview functionality

*   **Milestone 4 (Polish & Production):** ✅ Complete
    *   Comprehensive error handling and user feedback
    *   Responsive design for different screen sizes
    *   Feature flags for enabling/disabling capabilities
    *   Database initialization and migration handling

*   **Definition of Done:** ✅ All requirements met
    *   Functional AI-powered food detection
    *   Complete nutritional tracking workflow
    *   Interactive dashboard with data visualization
    * Robust error handling and user feedback
    * Clean, documented codebase with proper separation of concerns

## 8. Testing & Quality Strategy
*   **Unit Tests:** Not currently implemented (gap in current codebase)
    *   Should test: Database operations, configuration parsing, AI response parsing
    *   Mock external dependencies (Gemini API) for reliable testing

*   **Integration Tests:** Not currently implemented
    *   Should test: Full image analysis pipeline, database operations, UI workflows
    *   Test data: Sample meal images with expected nutritional outputs

*   **Quality Assurance:**
    *   Error handling for API failures and invalid inputs
    *   Input validation for file uploads and user data
    *   Graceful degradation when AI services are unavailable
    *   Database constraints and referential integrity

*   **Performance Considerations:**
    *   Image size limits (10MB default) to prevent memory issues
    *   Efficient database queries with proper indexing
    *   Lazy loading of historical data to maintain responsive UI

## 9. Future Improvements (Roadmap)
*   **Enhanced AI Capabilities:**
    *   Support for packaged food barcode scanning
    *   Meal portion size estimation and adjustment
    *   Integration with recipe databases for complex dishes

*   **User Experience Enhancements:**
    *   Dark mode support and theme customization
    *   Mobile-responsive design improvements
    *   Offline mode for data entry with sync capabilities

*   **Advanced Features:**
    *   Nutritional goal setting and progress tracking
    *   Meal planning and recipe suggestions based on history
    *   Integration with fitness trackers and health apps
    *   Export functionality for nutrition data (CSV, PDF reports)

*   **Data and Analytics:**
    *   Advanced nutritional insights and recommendations
    * - Trend analysis over extended periods
    *   Comparison with dietary guidelines and recommendations
    *   Custom reports and data visualization options

---

# 💡 Implementation Notes

### Technical Strengths
1. **Clean Separation of Concerns:** Well-organized modules with clear responsibilities
2. **Robust Configuration:** Environment-based configuration with sensible defaults
3. **AI Integration:** Sophisticated two-step AI pipeline (detection + nutrition analysis)
4. **User Experience:** Intuitive Streamlit interface with interactive visualizations
5. **Data Persistence:** Proper relational database design with foreign key constraints

### Areas for Enhancement
1. **Testing Coverage:** No unit tests or integration tests currently implemented
2. **Error Recovery:** Limited retry mechanisms for AI API failures
3. **Performance:** No caching for AI results or database query optimization
4. **Security:** No input sanitization beyond basic Streamlit protections
5. **Accessibility:** Limited keyboard navigation and screen reader support

### Deployment Considerations
- Single-user application suitable for local deployment
- Requires Google Gemini API key for AI functionality
- SQLite database provides portability and easy backup
- Streamlit makes deployment straightforward with minimal infrastructure requirements