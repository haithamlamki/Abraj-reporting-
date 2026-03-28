export interface DimRig {
  rig_id: number
  rig_name: string
  rig_type: string
  status: string
}

export interface Revenue {
  id: number
  rig_id: number
  year: number
  month: number
  revenue_amount: number
  currency: string
}

export interface BillingNpt {
  id: number
  rig_id: number
  year: number
  month: number
  npt_hours: number
  npt_cost: number
  category: string
}

// Additional types will be added as needed per phase
