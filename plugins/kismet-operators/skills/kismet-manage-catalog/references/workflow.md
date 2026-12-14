# Groups, older installs and collection branding

Use catalog operations when the connector offers them. A missing action leaves that part of the job open. The existing `managing-your-catalog` guide covers group curation and older catalog operations.

## Curate a group

Find candidate homes, inspect current membership, create a draft group if requested, then preview the proposed membership. The group tools are `list_groups`, `get_group`, `create_group`, `update_group`, `set_group_properties`, `set_group_faqs` and `set_group_serving_url`. Keep the group unpublished unless the operator asks to publish. State whether the membership change adds, removes or replaces homes. FAQ updates replace the whole set. Preserve other entries and link catalog entities by the supported slug reference. Return the actual management link from the receipt.

## Earlier installs

When the new operation for the job is absent, inspect the schema for the earlier operation. Home reads use `list_properties`, `search_properties`, `get_property` or `get_metafields`. A missing stored value means “not recorded.”

For an app-owned value, look for the owning app’s tools. If its developer supplies a correction workflow, follow its permission and confirmation steps and check the result. A generic catalog or metafield write, including creating a replacement under another namespace, cannot correct the owning app’s record.

For a new manager-owned custom attribute, the home owner type is `product` and its owner ID is its slug. Use `define_metafield` to preview a definition under `custom`, with a lowercase snake_case key and a supported type such as `boolean` or `single_line_text_field`. Set choices with `validations.choices`. Confirm the definition before previewing values with `set_metafields`. Display the proposed values and confirm with the returned compare digests after approval. Enable guest-facing access only on request. A request for a preview ends with the preview.

## Collection identity and fixtures

Use `update_collection` to change the collection’s name, description, website, logo, colors, contact, managing entity or HQ address. An empty string clears a value and an address replaces the whole HQ address. A home’s location is a separate field. Collection creation leaves existing collections unchanged. Refer requests to change a collection slug or canonical URL to Kismet.

Use `get_fixture_status` to inspect fixtures. `set_fixture_rules` previews a draft for staging. `set_fixture_css` changes the shared stylesheet used by every consumer. `publish_fixtures` publishes a reviewed draft. Show the scope before requesting confirmation.
