---
title: '__PROJECT_NAME__'
id: __HOME_ID__
blueprint: page
page_builder:
  -
    id: block-hero
    type: hero
    enabled: true
    heading: '__PROJECT_NAME__'
    background_image: placeholder-wide.png
    intro: |
      <p>This home page shows one of every block in the page builder, filled with sample copy. Replace the text from the control panel, switch off what you do not need, or delete it.</p>
    cta_label: 'Get in touch'
    cta_url: '#contact'
    announcement:
      eyebrow: 'Highlight card'
      heading: 'An optional card for news, an opening or an offer'
      body: 'It is part of the hero. Leave its heading empty and the card disappears.'
      link_label: 'Read more'
      link_url: '#contact'
  -
    id: block-page-header
    type: page_header
    enabled: true
    eyebrow: 'Page header'
    heading: 'Interior pages start with this block'
    lead: 'It takes the place of the hero on every page except the home page. It is here only so you can see it; delete it from this page.'
  -
    id: block-highlights
    type: highlights
    enabled: true
    heading: 'Highlights: a few short statements'
    items:
      -
        id: highlight-1
        statement: 'Each statement gets a number from its position, so reordering them in the CP never leaves a stale label.'
      -
        id: highlight-2
        statement: 'Three or six items fill the grid best on wide screens.'
      -
        id: highlight-3
        statement: 'Keep them to one or two sentences; longer copy belongs in Rich text.'
  -
    id: block-intro
    type: rich_text
    enabled: true
    content: |
      <h2>Rich text</h2>
      <p>A plain block of <strong>formatted copy</strong>, written in the Bard editor: headings, <a href="#contact">links</a>, lists, quotes and <code>inline code</code>.</p>
      <ul><li>Every section on this page is a set in the page builder.</li><li>A new kind of section means a new set in the page blueprint and a matching partial in <code>resources/views/blocks/</code>.</li></ul>
      <blockquote><p>Nothing on this page needs a developer to change.</p></blockquote>
  -
    id: block-columns
    type: columns
    enabled: true
    left: |
      <h2>Two columns</h2><p>Two blocks of copy side by side, each with its own headings. They stack on small screens.</p>
    right: |
      <h2>When to use it</h2><p>For a couple of longer, uneven blocks of prose. For many short, even groups, use Directory instead.</p>
  -
    id: block-image
    type: image_band
    enabled: true
    image: placeholder-wide.png
    background: deep
  -
    id: block-directory
    type: directory
    enabled: true
    groups:
      -
        id: directory-1
        label: 'Address'
        lines: |-
          Street 1
          1234 AB City
      -
        id: directory-2
        label: 'Email'
        lines: |-
          hello@example.com
          info@example.com
      -
        id: directory-3
        label: 'Online'
        lines: |-
          example.com
          github.com/example
  -
    id: block-people
    type: people
    enabled: true
    heading: 'People'
    lead: 'Profiles for a team, a board or advisors. The photo is optional.'
    items:
      -
        id: person-1
        name: 'First Person'
        role: 'Role or job title'
        photo: placeholder-portrait.png
        bio: '<p>A short bio of one or two sentences.</p>'
      -
        id: person-2
        name: 'Second Person'
        role: 'Role or job title'
        photo: placeholder-portrait.png
        bio: '<p>Upload real photos under Assets and pick them here.</p>'
  -
    id: block-video
    type: video
    enabled: true
    title: 'Video'
    youtube_id: aqz-KE-bpKQ
    background: brand
  -
    id: block-form
    type: form
    enabled: true
    heading: 'Form'
    intro: 'Shows one of the forms under Tools → Forms. Submissions are stored there.'
    form_handle: contact
  -
    id: block-cta
    type: cta_panels
    enabled: true
    panels:
      -
        id: panel-1
        title: 'CTA panels'
        body: 'Calls to action side by side at the foot of a page. The first button is the main one.'
        style: deep
        buttons:
          -
            id: button-1
            label: 'Get in touch'
            url: '#contact'
          -
            id: button-2
            label: 'Secondary'
            url: '#'
      -
        id: panel-2
        title: 'A second panel'
        body: 'Each panel picks its own style: dark panel or brand colour.'
        style: brand
        buttons:
          -
            id: button-3
            label: 'Learn more'
            url: '#'
---
