// Checks that what the mock returns has exactly the shape the API contract describes, by validating
// it against the schemas in docs/architecture/openapi.yaml. If Eric changes the contract, this fails
// until the mock is updated, so the frontend never drifts from the backend's promise.
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import Ajv2020 from 'ajv/dist/2020'
import addFormats from 'ajv-formats'
import { parse } from 'yaml'
import { createMockApi } from '../mock'
import { ApiError } from '../types'

// TWEN_CONTRACT lets you check the mock against a contract file that is not on main yet.
const contractPath = process.env.TWEN_CONTRACT ?? resolve(__dirname, '../../../../docs/architecture/openapi.yaml')
const contract = parse(readFileSync(contractPath, 'utf8'))
const version: string = contract.info.version
// The mock follows contract v0.2 (PR #55). Until that is merged, main still has v0.1.
const isV02 = /^0\.2\./.test(version)

function validator(schemaName: string) {
  const ajv = new Ajv2020({ strict: false, allErrors: true })
  addFormats(ajv)
  ajv.addSchema({ $id: 'openapi', components: contract.components }, 'openapi')
  return ajv.compile({ $ref: `openapi#/components/schemas/${schemaName}` })
}

describe.skipIf(!isV02)(`mock matches the API contract (v${version})`, () => {
  const api = createMockApi({ delayMs: 0, now: () => Date.parse('2026-11-30T10:00:00Z') })

  it('every ticket in the queue is a valid Ticket', async () => {
    const check = validator('Ticket')
    const { tickets } = await api.getQueue('demo-opd', ['waiting', 'notified', 'arrived', 'called', 'seen', 'no_show', 'cancelled'])
    expect(tickets.length).toBeGreaterThan(0)
    for (const t of tickets) {
      expect(check(t), `${t.code}: ${JSON.stringify(check.errors)}`).toBe(true)
    }
  })

  it('the clinic is a valid Clinic', async () => {
    const check = validator('Clinic')
    const clinic = await api.getClinic('demo-opd')
    expect(check(clinic), JSON.stringify(check.errors)).toBe(true)
  })

  it('a web ticket is a valid PublicTicket, with no extra fields', async () => {
    const check = validator('PublicTicket')
    const t = await api.joinFromWeb('demo-opd', { phone: '+233244000199', travelBand: '15_30', language: 'en' })
    expect(check(t), JSON.stringify(check.errors)).toBe(true)
    expect(Object.keys(t).sort()).toEqual(Object.keys(contract.components.schemas.PublicTicket.properties).sort())
  })

  // v0.2.1 (PR #80): a refused move answers with the ticket as it is now.
  it.skipIf(!contract.components.schemas.TicketConflictProblem)('a refused move is a valid TicketConflictProblem', async () => {
    const check = validator('TicketConflictProblem')
    const waiting = (await api.getQueue('demo-opd', ['waiting'])).tickets[0]
    const error = await api.callTicket(waiting.id).catch((e: unknown) => e)
    expect(error).toBeInstanceOf(ApiError)
    const body = (error as ApiError).problem
    expect(body.type).toBe('urn:twen:problem:ticket-conflict')
    expect(check(body), JSON.stringify(check.errors)).toBe(true)
  })

  it('the validator really rejects a bad ticket', async () => {
    const check = validator('Ticket')
    const [t] = (await api.getQueue('demo-opd')).tickets
    expect(check({ ...t, status: 'at_desk' })).toBe(false)
    expect(check({ ...t, code: 'A1' })).toBe(false)
  })
})
