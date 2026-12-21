# Publishing an OCC installation

Edit projects.json and run `python tools/publish.py` from the repository root with Python 3.10+ and Pillow. The site serves checked-in HTML. Run it again after changing the shared blog header or footer. Review the diff and commit the generated pages, changed host pages, sitemap, redirects and photos together.

- Confirm the location, permission, finish and images from job records or a published OCC project. A filename alone is insufficient. Never put customer contact information here.
- Duplicate a project object with a unique slug, title, description and project-specific text. Put the photo path and its visible description in each pair. Put the main shot first. Use optimized photos.
- Use the existing service and city slugs without extensions. Use service-areas if the town has no page. The optional also array links another relevant service. The gallery is automatic.
- Set color to a verified entry in colors, or use colorLabel for a descriptive finish without a catalog match. A new guide needs a distinct description, practical advice and a real example. Use swatch only if confirmed.
- Verify the service and city links, mobile layout, gallery, calculator, sitemap, response headers and canonical on the deployed site. For a removed page, plan a permanent equivalent route in legacy.json and remove the obsolete sitemap entry and file intentionally.
- Record the OCC post permalink in source. Match the actual image, check the location and project caption, and keep any named blend tied to that particular installation. Service areas, ad targeting, filenames and old gallery captions alone are insufficient.
- The charcoal description refers to the gray appearance of the Ozark floor. It is not a catalog SKU. Domino is the Wild Horse job and Raven is the Republic job. Historical image URLs are retained for incoming links.

The first three entries in projects.json appear on the homepage. Put new installations first. Optional homeTitle and homeSummary fields shorten the card copy. Run python tools/publish.py and include index.html when publishing.
