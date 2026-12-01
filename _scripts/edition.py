"""Edition settings shared by postrender.py and build_pdf.py.

The Arizona Edition uses the defaults below. A regional edition (built by _scripts/build_region.py)
writes an edition.json file at the project root that overrides any of these keys.
"""
import json, os

DEFAULTS = {
    'edition': 'Arizona Edition',                      # shown in the sidebar, hero kicker, PDF
    'label': 'Arizona connection',                     # green-box label
    'pdf': 'Environmental-Biology-Arizona-Edition.pdf',
    'banner': 'images/front/banner_dragoon-mountains_2400x800.jpg',   # '' for no banner
    'banner_alt': 'Granite peaks of the Dragoon Mountains near Cochise Stronghold under a cloudy sky.',
    'banner_caption': 'The Dragoon Mountains near Cochise Stronghold, Cochise County.',
    'banner_credit': 'Steve Merkley, April 2019, CC BY-NC 4.0',
    'lineage': 'An Arizona Edition of Matthew R. Fisher’s <i>Environmental Biology</i>',
    'adapted_from': 'Adapted from <i>Environmental Biology</i> by Matthew R. Fisher (CC BY 4.0).',
}


def load(root='.'):
    cfg = dict(DEFAULTS)
    path = os.path.join(root, 'edition.json')
    if os.path.exists(path):
        cfg.update(json.load(open(path, encoding='utf-8')))
    return cfg
