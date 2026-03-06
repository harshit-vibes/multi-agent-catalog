# Multi-Agent Catalog System: Educational Prototype Design

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:writing-plans to create implementation plan.

**Goal:** Build a production-grade educational notebook demonstrating multi-agent AI with structured outputs for product catalog generation. Code is reusable for real production deployment.

**Vision:** Developers learn how agents collaborate with predefined schemas and templates instead of generative AI. The notebook teaches patterns while providing real, extractable code for production use.

---

## Architecture

### Four-Agent DAG Pipeline

```
Product Image + Metadata
    ↓
[Agent 1: Image Analyzer] → Extracts features (structured)
    ↓
[Agent 2: Data Mapper] → Maps to Product schema (validated)
    ↓
[Agent 3: Template Filler] → Populates markdown template
    ↓
[Agent 4: PDF Generator] → Renders to styled PDF
    ↓
Final Catalog PDF
```

Each agent:
- Has **clear input/output contracts**
- **Validates** data against schema
- **Transforms** data without generation
- Produces **structured, traceable outputs**

### File Organization

```
lyzr-demos/
├── notebooks/
│   └── multi_agent_catalog_poc.ipynb          (Main educational notebook)
├── assets/
│   ├── images/
│   │   ├── product_1.jpg                      (Real sample images)
│   │   ├── product_2.jpg
│   │   └── product_3.jpg
│   ├── metadata/
│   │   ├── product_1_extracted.json           (Pre-extracted metadata)
│   │   ├── product_2_extracted.json
│   │   └── product_3_extracted.json
│   └── templates/
│       └── catalog_template.md                (Markdown template with placeholders)
├── src/
│   ├── agents.py                              (Production-ready agent code)
│   ├── schema.py                              (Product schema)
│   ├── template_renderer.py                   (Markdown to PDF converter)
│   └── config.py                              (Configuration)
└── requirements.txt
```

---

## Notebook Structure (14 Cells)

### Cell 0: Dependencies & Setup
- Import statements
- Load configuration
- Set up logging

### Cell 1: Introduction & Learning Objectives
- What is agentic AI vs. generative AI
- What this demo teaches
- Key concepts: schemas, templates, structured outputs

### Cell 2: Visual DAG Diagram
- ASCII art or flowchart showing agent pipeline
- Data flow between agents
- Clear visualization of agent responsibilities

### Cell 3: Product Schema Definition
- Pydantic or dataclass with all fields
- Validation rules
- Show what agents must produce

### Cell 4: Markdown Catalog Template
- Display the predefined template
- Show placeholders: `{product_name}`, `{price}`, `{features}`, etc.
- Explain how agents fill the template

### Cell 5: Load Assets & Mock Data
- Load 3 real product images from `assets/images/`
- Load pre-extracted metadata from `assets/metadata/`
- Show the data structure (not generated, extracted)

### Cell 6: Agent 1 - Image Analyzer
- Class definition with `analyze()` method
- Shows structured extraction (not generation)
- For demo: loads pre-extracted metadata from JSON
- Returns structured dict/dataclass
- Inline comments explaining production patterns

### Cell 7: Agent 2 - Data Mapper
- Class definition with `map_to_schema()` method
- Takes extracted data from Agent 1
- Maps to Product schema
- Validates all required fields
- Returns Product instance

### Cell 8: Agent 3 - Template Filler
- Class definition with `fill_template()` method
- Takes Product from Agent 2
- Reads markdown template
- Substitutes placeholders with product data
- Returns filled markdown string

### Cell 9: Agent 4 - PDF Generator
- Class definition with `generate_pdf()` method
- Takes filled markdown from Agent 3
- Converts to styled PDF
- Uses reportlab or similar
- Returns PDF path

### Cell 10: Batch Processing (Overview)
- Process 3 products through pipeline
- Show summary table of results
- Display: product name, schema validation status, PDF generated
- Quick overview of agent workflow

### Cell 11: Deep-Dive Example (One Product)
- Detailed walkthrough of 1 product
- Show Agent 1 output (extracted data)
- Show Agent 2 output (mapped schema)
- Show Agent 3 output (filled template)
- Show Agent 4 output (final PDF)
- Explain transformations at each step
- Demonstrate schema validation

### Cell 12: Production Code Export
- Show how to extract agent code to `src/agents.py`
- Explain how to use in production
- Configuration management
- Error handling patterns

### Cell 13: Validation & Testing
- Run schema validation tests
- Verify PDF output
- Check template filling accuracy
- 6 validation tests (like before)

### Cell 14: Next Steps for Developers
- How to integrate with real Lyzr services
- Where to add actual image processing
- Where to add real metadata extraction
- Production deployment considerations

---

## Key Educational Points

### What Developers Learn

1. **Multi-Agent Collaboration**
   - How agents pass data through a DAG
   - Clear input/output contracts
   - Agent orchestration patterns

2. **Structured Outputs**
   - Contrast with generative AI
   - Schema enforcement at each step
   - Validation-first approach

3. **Template-Driven Design**
   - Separation of data from presentation
   - Markdown as source of truth
   - Flexible template modification

4. **Production Patterns**
   - Error handling
   - Input validation
   - Configuration management
   - Extractable, reusable code

### What Makes It Production-Ready

- **Real dataclasses/Pydantic models** (not dicts)
- **Proper validation** at each agent
- **Extractable agent code** to `src/` folder
- **Configuration-driven** (paths, templates)
- **Error handling** throughout
- **Documented code patterns** for production use

---

## Mock Data & Assets

### Product Images
- 3 realistic sample images (laptop, coffee mug, sneakers)
- Can be generated or real images
- Stored in `assets/images/`
- Used for visual demonstration

### Extracted Metadata
- Pre-extracted metadata as JSON files
- Simulates what Image Analyzer would extract
- One JSON file per product in `assets/metadata/`
- Example structure:
  ```json
  {
    "name": "Premium Wireless Headphones",
    "category": "Electronics",
    "price": 199.99,
    "key_features": ["Noise Cancellation", "40hr Battery"],
    "materials": "Aluminum, Silicone",
    "dimensions": "20x18x8 cm",
    "target_audience": "Music Professionals",
    "special_attributes": ["Eco-friendly", "5-year warranty"]
  }
  ```

### Markdown Template
- Single template file: `assets/templates/catalog_template.md`
- Contains placeholders for each product
- Shows how template structure guides agent outputs
- Example:
  ```markdown
  # {product_name}

  **Category:** {category}
  **Price:** ${price}

  ## Description
  {description}

  ## Features
  {features_list}

  ## Materials & Specs
  Materials: {materials}
  Dimensions: {dimensions}
  ```

---

## Development Notes

### Agent Design Principles

1. **Single Responsibility** - Each agent does one thing well
2. **Contract-Based** - Clear input/output types
3. **Stateless** - Agents don't maintain state
4. **Validating** - Each agent validates its inputs/outputs
5. **Traceable** - Clear visibility into what each agent does

### Production Readiness Checklist

- [ ] All agents validate inputs
- [ ] All agents return typed outputs
- [ ] Schema enforcement via Pydantic/dataclass
- [ ] Error messages are clear and actionable
- [ ] Configuration is externalized
- [ ] Code is extractable to `src/` folder
- [ ] Documentation explains patterns
- [ ] Mock data is realistic
- [ ] Template is flexible and clear

### Integration with Lyzr (Future)

When moving to production, replace:
- Agent 1: `extract_metadata_from_image()` → Lyzr vision AI
- Custom Image Analyzer → Lyzr-powered analyzer
- Template filling → Lyzr template engine (if available)
- PDF generation → Lyzr document generation service

---

## Success Criteria

The notebook succeeds when:
- ✅ Developers understand multi-agent architecture
- ✅ Code demonstrates structured outputs (not generative)
- ✅ Each agent's responsibility is clear
- ✅ Schema validation is visible and enforced
- ✅ Code is production-ready and extractable
- ✅ Mock data is realistic and helpful
- ✅ Step-by-step explanation is clear
- ✅ Deep-dive shows data transformations at each stage
- ✅ Batch processing shows scalability
- ✅ Validation proves correctness

---

## Tech Stack

- **Notebook:** Jupyter
- **Data Validation:** Pydantic v2 or dataclass
- **PDF Generation:** reportlab
- **Template Rendering:** Jinja2 or simple string substitution
- **Dependencies:** Same as before + any needed for new features

---

## Timeline & Complexity

- **Estimated effort:** 4-6 hours
- **Complexity:** Medium (more structure, better organization)
- **Risk:** Low (building on existing foundation)
- **Reusability:** High (extractable production code)

