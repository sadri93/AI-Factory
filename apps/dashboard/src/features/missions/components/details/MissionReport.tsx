import type { ReactNode } from 'react'

import { parseReport } from '../../lib/report'

const headingStyles = {
  1: 'text-xl font-semibold',
  2: 'mt-6 text-base font-semibold',
  3: 'mt-4 text-sm font-semibold',
} as const

export function MissionReport({ markdown }: { markdown: string }) {
  return (
    <article className="space-y-3 text-sm leading-relaxed">
      {parseReport(markdown).map((block, index): ReactNode => {
        switch (block.kind) {
          case 'heading': {
            const Heading = `h${block.level + 1}` as 'h2' | 'h3' | 'h4'
            return (
              <Heading key={index} className={headingStyles[block.level]}>
                {block.text}
              </Heading>
            )
          }
          case 'list':
            return (
              <ul key={index} className="list-disc space-y-1 pl-5 marker:text-muted-foreground">
                {block.items.map((item, itemIndex) => (
                  <li key={itemIndex}>{item}</li>
                ))}
              </ul>
            )
          case 'paragraph':
            return (
              <p key={index} className="break-words text-muted-foreground">
                {block.text}
              </p>
            )
        }
      })}
    </article>
  )
}
