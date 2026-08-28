import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { App } from './App'
import { AppProviders } from './providers/AppProviders'

describe('App shell', () => {
  it('renders the Emotions Diary heading', () => {
    render(
      <AppProviders>
        <App />
      </AppProviders>,
    )

    expect(
      screen.getByRole('heading', { level: 1, name: 'Emotions Diary' }),
    ).toBeInTheDocument()
  })

  it('renders the supporting text', () => {
    render(
      <AppProviders>
        <App />
      </AppProviders>,
    )

    expect(screen.getByText(/under construction/i)).toBeInTheDocument()
  })
})
