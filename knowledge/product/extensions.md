# Graph extension SDK v1

Use the [Fjord Strata manifest](../../web/src/fjord.extension.json) as a starting point. The UI stores up to 16 installed manifests and enable flags in browser storage for the local app origin. Projects store expanded nodes. The extension is a declarative graph recipe with a generated control panel. It has no scripting, filesystem or network API.

## Inspect the contract

Run these commands with the project Python environment active. The JSON files are read by the CLI. The same operations are available via MCP as extension_catalog, expand_extension and create_extension.

    python -m ymirland extension-catalog
    python -m ymirland expand-extension --manifest @web/src/fjord.extension.json

The catalog reports the supported node names, amount limits, typed ports, numeric parameters and size limits. Extension IDs, control keys and input keys start with a lowercase ASCII letter and allow up to 39 more lowercase letters, digits, underscores or hyphens. Use a unique ID. Names and control labels are printable and up to 48 characters without slashes. Only integer API version 1 is accepted.

## Build a panel

A manifest is a UTF-8 JSON object up to 64 KiB. The required keys are api, id, name, nodes and output. Optional inputs maps up to four names to h (height), m (mask) or t (texture). Optional controls maps up to twelve keys to objects containing label, min, max and default. Use integer bounds. Only declare inputs and controls referenced by the recipe.

List 1–32 nodes in evaluation order. Give each node an op and amount. Use the catalog to choose additional numeric parameters. Numeric references like "$altitude" bind a control. Links a, b, mask and c take an earlier zero-based node index or an external input like "$terrain". The mask link is optional. Use a zero-based index for output. The editor adds a uniquely named group. Colour stops, path points, labels and resolution are supported. File-backed nodes and filter stacks can be connected as external inputs. Embedded scripts, unknown fields and incompatible links are rejected.

## Expand and capture

Save the following graph as graph.json.

    {"nodes":[{"op":"mountain","amount":38}],"output":0}

Use the following command to append the sample and select its output. The resulting graph is in the graph field of the response.

    python -m ymirland expand-extension --manifest @web/src/fjord.extension.json --graph @graph.json --bindings '{"terrain":0}' --values '{"terraces":15}'

Save that field alone as expanded.json. Capture the selected group into a new manifest.

    python -m ymirland create-extension --graph @expanded.json --name Nordlys

The manifest field can be opened from the Library. Capture follows upstream nodes within the exact same group. Other groups and unsupported upstream operators become external inputs. Remove expressions and bypass before capture. Up to twelve eligible amounts become sliders, while remaining numeric values stay fixed. Generated panels can be adapted by editing the downloaded JSON.
