import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { Compartments, Status } from './components';
describe('design system', () => { it('renders four compartments and simulation treatment', () => { render(<Compartments levels={[10,20,30,40]} />); expect(screen.getAllByText(/% full/)).toHaveLength(4); expect(screen.getByText('SIMULATED')).toBeTruthy(); }); it('pairs status with a text label', () => { render(<Status label="Fault" state="fault" />); expect(screen.getByText('Fault')).toBeTruthy(); }); });
