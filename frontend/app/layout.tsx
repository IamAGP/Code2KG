import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Code2KG - Code Knowledge Graph Explorer',
  description: 'Convert code repositories into queryable knowledge graphs',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
