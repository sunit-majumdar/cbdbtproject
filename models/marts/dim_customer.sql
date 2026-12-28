select 
    {{ dbt_utils.generate_surrogate_key(['customer_id', 'dbt_valid_from']) }} as customer_key, 
    customer_id, 
    first_name, 
    last_name, 
    first_name || ' ' || last_name       as full_name, 
    city, 
    country, 
    favourite_brand, 
    sign_up_date, 
    case when dbt_valid_from = min(dbt_valid_from) over (partition by customer_id) then '1900-01-01' else dbt_valid_from end as valid_from, 
    coalesce(dbt_valid_to, '9999-12-31') as valid_to, 
    dbt_valid_to is null                 as is_current 
from {{ ref('customers_snapshot') }} 
