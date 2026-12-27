# Troubleshooting

- **Access required:** after a restart, use the new private URL in the README instructions. The old token is no longer valid. Wait for the initial data preparation before requesting the URL.
- **Missing output:** Compose uses a named volume. Use docker compose cp as documented. A host bind mount may not map UID 10001 correctly under rootless Docker.
- **Unknown block:** check the Markdown header, unique id, string version and parameter names. Do not put executable templates in custom-blocks/. Reload after editing.
- **Invalid choice:** the renderer is Python only. It never falls back to R. Select a disease and years present in the saved bundle.
- **Source identity mismatch:** recreate the source_identity record for the exact checkout or restore the recorded input files. Never edit a hash to suppress a failed verification.
- **Missing charts:** open the full HTML file in a browser with JavaScript enabled. The PDF contains static graphics and tables. No external chart CDN is required.
