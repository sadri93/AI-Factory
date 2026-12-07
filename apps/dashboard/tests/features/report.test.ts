import { describe, expect, it } from 'vitest'

import { parseReport } from '@/features/missions/lib/report'

describe('parseReport', () => {
  it('groups headings, consecutive bullets and paragraphs without interpreting HTML', () => {
    const blocks = parseReport(
      [
        '# Title',
        '',
        '## Findings',
        '#### Seller',
        '- First [1]',
        '* Second',
        '',
        '<script>x</script>',
      ].join('\n'),
    )

    expect(blocks).toEqual([
      { kind: 'heading', level: 1, text: 'Title' },
      { kind: 'heading', level: 2, text: 'Findings' },
      { kind: 'heading', level: 4, text: 'Seller' },
      { kind: 'list', items: ['First [1]', 'Second'] },
      { kind: 'paragraph', text: '<script>x</script>' },
    ])
  })
})
