# Publishing an OCC installation

Edit projects.json and run `python tools/publish.py` from the repository root with Python 3.10+ and Pillow. The site serves checked-in HTML. Run it again after changing the shared blog header or footer. Review the diff and commit the generated pages, changed host pages, sitemap, redirects and photos together.

- Confirm the location, permission, finish and images from job records or a published OCC project. A filename alone is insufficient. Never put customer contact information here.
- Duplicate a project object with a unique slug, title, description and project-specific text. Put the photo path and its visible description in each pair. Put the main shot first. Use optimized photos.
- Use the existing service and city slugs without extensions. Use service-areas if the town has no page. The optional also array links another relevant service. The gallery is automatic.
- Set color to a verified entry in colors, or use colorLabel for a descriptive finish without a catalog match. A new guide needs a distinct description, practical advice and a real example. Use swatch only if confirmed.
- Verify the service and city links, mobile layout, gallery, calculator, sitemap, response headers and canonical on the deployed site. For a removed page, plan a permanent equivalent route in legacy.json and remove the obsolete sitemap entry and file intentionally.
- Project sources for this batch are the existing Springfield and Nixa homepage cards, Nixa gallery, Springfield showroom feature, commercial Purdy Fire Protection District gallery and installation photographs. Charcoal describes appearance and is not assigned a catalog SKU.

Run `python tools/preview.py` to create small WebP candidates for new lazy-loaded root images. Keep the original source for larger screens and lightboxes. If replacing an existing photo, regenerate its preview by removing the old srcset and sizes attributes before running the script.
