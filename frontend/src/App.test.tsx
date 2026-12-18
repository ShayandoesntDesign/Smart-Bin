import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, beforeEach } from 'vitest';
import App from './App';
describe('public website', () => { beforeEach(() => { window.location.hash = ''; });
  it('navigates to the products page', () => { render(<App />); fireEvent.click(screen.getByRole('link', { name: 'Products' })); expect(screen.getByRole('heading', { name: 'Products' })).toBeTruthy(); });
  it('validates the contact form without pretending to send', () => { window.location.hash = 'contact'; render(<App />); fireEvent.click(screen.getByRole('button', { name: 'Validate inquiry' })); expect(screen.getByRole('alert').textContent).toContain('Please complete'); fireEvent.change(screen.getByLabelText('Name'), { target: { value: 'Test' } }); fireEvent.change(screen.getByLabelText('Email'), { target: { value: 'test@example.com' } }); fireEvent.change(screen.getByLabelText('Message'), { target: { value: 'Hello' } }); fireEvent.click(screen.getByRole('button', { name: 'Validate inquiry' })); expect(screen.getByRole('status').textContent).toContain('no delivery service is configured'); });
});
