# Resultado do Prompt Chaining

## SCHEMA (Gerado pelo GPT-3.5-turbo)
```json
{
  "type": "object",
  "properties": {
    "id": {
      "type": "string",
      "format": "uuid"
    },
    "name": {
      "type": "string"
    },
    "description": {
      "type": "string"
    },
    "price": {
      "type": "number",
      "minimum": 0
    },
    "stock": {
      "type": "integer",
      "minimum": 0
    }
  },
  "required": ["name"]
}
```

## ROTAS & HANDLERS (Go) (Gerado pelo GPT-5-mini)
Abaixo segue um esboço prático e orientado a produção de rotas REST e handlers em Go para CRUD baseado no JSON Schema fornecido. Uso chi para roteamento e um repositório em memória com mutex — em produção troque pela camada de persistência (SQL/NoSQL). Validações mínimas são feitas conforme o schema (name obrigatório, price/stock >= 0). Tudo em um único arquivo `main.go` para facilitar leitura/execução.

Instalação das dependências:
```bash
go get github.com/go-chi/chi/v5
go get github.com/google/uuid
```

main.go:
```go
package main

import (
	"context"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/go-chi/chi/v5"
	"github.com/google/uuid"
)

/*
JSON Schema:
{
  "id": "uuid",
  "name": "string" (required),
  "description": "string",
  "price": "number" >= 0,
  "stock": "integer" >= 0
}
*/

// Product model matching the schema
type Product struct {
	ID          string   `json:"id"`
	Name        string   `json:"name"`
	Description *string  `json:"description,omitempty"`
	Price       *float64 `json:"price,omitempty"`
	Stock       *int     `json:"stock,omitempty"`
}

// Validate validates the product according to the schema rules.
// For creation, ID is ignored (server-generated). Name is required.
func (p *Product) Validate() error {
	if strings.TrimSpace(p.Name) == "" {
		return errors.New("name is required")
	}
	if p.Price != nil && *p.Price < 0 {
		return errors.New("price must be >= 0")
	}
	if p.Stock != nil && *p.Stock < 0 {
		return errors.New("stock must be >= 0")
	}
	return nil
}

// Repository interface for products - allows swapping backing store.
type ProductRepo interface {
	Create(ctx context.Context, p Product) (Product, error)
	Get(ctx context.Context, id string) (Product, error)
	List(ctx context.Context, limit, offset int) ([]Product, error)
	Update(ctx context.Context, p Product) (Product, error)
	Delete(ctx context.Context, id string) error
}

// In-memory repository implementation (safe for concurrent access)
type InMemoryRepo struct {
	mu   sync.RWMutex
	data map[string]Product
}

func NewInMemoryRepo() *InMemoryRepo {
	return &InMemoryRepo{
		data: make(map[string]Product),
	}
}

func (r *InMemoryRepo) Create(ctx context.Context, p Product) (Product, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	r.data[p.ID] = p
	return p, nil
}

func (r *InMemoryRepo) Get(ctx context.Context, id string) (Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	p, ok := r.data[id]
	if !ok {
		return Product{}, ErrNotFound
	}
	return p, nil
}

func (r *InMemoryRepo) List(ctx context.Context, limit, offset int) ([]Product, error) {
	r.mu.RLock()
	defer r.mu.RUnlock()
	out := make([]Product, 0, len(r.data))
	for _, p := range r.data {
		out = append(out, p)
	}
	// simple pagination (not stable order in map; for demo only)
	start := offset
	if start > len(out) {
		start = len(out)
	}
	end := offset + limit
	if end > len(out) {
		end = len(out)
	}
	return out[start:end], nil
}

func (r *InMemoryRepo) Update(ctx context.Context, p Product) (Product, error) {
	r.mu.Lock()
	defer r.mu.Unlock()
	if _, ok := r.data[p.ID]; !ok {
		return Product{}, ErrNotFound
	}
	r.data[p.ID] = p
	return p, nil
}

func (r *InMemoryRepo) Delete(ctx context.Context, id string) error {
	r.mu.Lock()
	defer r.mu.Unlock()
	if _, ok := r.data[id]; !ok {
		return ErrNotFound
	}
	delete(r.data, id)
	return nil
}

var ErrNotFound = errors.New("not found")

// Handlers
type API struct {
	repo ProductRepo
}

func NewAPI(r ProductRepo) *API {
	return &API{repo: r}
}

// Helpers to write JSON responses and errors
func respondJSON(w http.ResponseWriter, status int, v interface{}) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

func respondError(w http.ResponseWriter, status int, msg string) {
	respondJSON(w, status, map[string]string{"error": msg})
}

// Create product: POST /products
// Body: JSON product without id (server generates)
func (a *API) CreateProduct(w http.ResponseWriter, r *http.Request) {
	// limit body size to avoid DoS
	r.Body = http.MaxBytesReader(w, r.Body, 1<<20) // 1 MB

	dec := json.NewDecoder(r.Body)
	dec.DisallowUnknownFields()

	var in Product
	if err := dec.Decode(&in); err != nil {
		respondError(w, http.StatusBadRequest, "invalid JSON: "+err.Error())
		return
	}
	if err := in.Validate(); err != nil {
		respondError(w, http.StatusBadRequest, err.Error())
		return
	}
	in.ID = uuid.NewString()
	created, err := a.repo.Create(r.Context(), in)
	if err != nil {
		respondError(w, http.StatusInternalServerError, "could not create product")
		return
	}
	// Return 201 with Location header
	w.Header().Set("Location", "/products/"+created.ID)
	respondJSON(w, http.StatusCreated, created)
}

// List products: GET /products?limit=10&offset=0
func (a *API) ListProducts(w http.ResponseWriter, r *http.Request) {
	limit := 100
	offset := 0
	if v := r.URL.Query().Get("limit"); v != "" {
		if val, err := strconv.Atoi(v); err == nil && val > 0 {
			limit = val
		}
	}
	if v := r.URL.Query().Get("offset"); v != "" {
		if val, err := strconv.Atoi(v); err == nil && val >= 0 {
			offset = val
		}
	}
	items, err := a.repo.List(r.Context(), limit, offset)
	if err != nil {
		respondError(w, http.StatusInternalServerError, "could not list products")
		return
	}
	respondJSON(w, http.StatusOK, items)
}

// Get product: GET /products/{id}
func (a *API) GetProduct(w http.ResponseWriter, r *http.Request) {
	id := chi.URLParam(r, "id")
	p, err := a.repo.Get(r.Context(), id)
	if err != nil {
		if err == ErrNotFound {
			respondError(w, http.StatusNotFound, "product not found")
			return
		}
		respondError(w, http.StatusInternalServerError, "could not fetch product")
		return
	}
	respondJSON(w, http.StatusOK, p)
}

// Update product (full replace): PUT /products/{id}
// Body must include name (required)
func (a *API) UpdateProduct(w http.ResponseWriter, r *http.Request) {
	id := chi.URLParam(r, "id")

	r.Body = http.MaxBytesReader(w, r.Body, 1<<20)
	dec := json.NewDecoder(r.Body)
	dec.DisallowUnknownFields()

	var in Product
	if err := dec.Decode(&in); err != nil {
		respondError(w, http.StatusBadRequest, "invalid JSON: "+err.Error())
		return
	}
	if err := in.Validate(); err != nil {
		respondError(w, http.StatusBadRequest, err.Error())
		return
	}
	in.ID = id // ensure ID is path param

	updated, err := a.repo.Update(r.Context(), in)
	if err != nil {
		if err == ErrNotFound {
			respondError(w, http.StatusNotFound, "product not found")
			return
		}
		respondError(w, http.StatusInternalServerError, "could not update product")
		return
	}
	respondJSON(w, http.StatusOK, updated)
}

// Delete product: DELETE /products/{id}
func (a *API) DeleteProduct(w http.ResponseWriter, r *http.Request) {
	id := chi.URLParam(r, "id")
	if err := a.repo.Delete(r.Context(), id); err != nil {
		if err == ErrNotFound {
			respondError(w, http.StatusNotFound, "product not found")
			return
		}
		respondError(w, http.StatusInternalServerError, "could not delete product")
		return
	}
	w.WriteHeader(http.StatusNoContent)
}

// Router setup
func (a *API) Routes() http.Handler {
	r := chi.NewRouter()
	// Basic middlewares
	r.Use(RequestLogger, Recoverer)

	r.Route("/products", func(r chi.Router) {
		r.Post("/", a.CreateProduct)       // POST /products
		r.Get("/", a.ListProducts)         // GET /products
		r.Route("/{id}", func(r chi.Router) {
			r.Get("/", a.GetProduct)       // GET /products/{id}
			r.Put("/", a.UpdateProduct)    // PUT /products/{id}
			r.Delete("/", a.DeleteProduct) // DELETE /products/{id}
		})
	})
	return r
}

// Simple logging middleware
func RequestLogger(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		next.ServeHTTP(w, r)
		log.Printf("%s %s %s", r.Method, r.URL.Path, time.Since(start))
	})
}

// Recoverer to avoid panics leaking
func Recoverer(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if rec := recover(); rec != nil {
				log.Printf("panic: %+v", rec)
				respondError(w, http.StatusInternalServerError, "internal server error")
			}
		}()
		next.ServeHTTP(w, r)
	})
}

func main() {
	repo := NewInMemoryRepo()
	api := NewAPI(repo)

	srv := &http.Server{
		Addr:         ":8080",
		Handler:      api.Routes(),
		ReadTimeout:  5 * time.Second,
		WriteTimeout: 10 * time.Second,
		IdleTimeout:  60 * time.Second,
	}

	log.Println("listening on :8080")
	if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
		log.Fatalf("server error: %v", err)
	}
}
```

Rotas geradas:
- POST   /products           -> criar produto (retorna 201 + Location)
- GET    /products           -> listar (query: limit, offset)
- GET    /products/{id}      -> obter produto
- PUT    /products/{id}      -> atualizar (substituir)
- DELETE /products/{id}      -> deletar (204 No Content)

Observações de produção:
- Substitua o repositório em memória por uma implementação com banco (SQL/NoSQL) e transações.
- Adicionar autenticação/authorization, request tracing, metrics e testes unitários/integrados.
- Para atualizações parciais, implemente PATCH com merging ou use JSON Merge Patch.
- Validações mais ricas podem usar pacotes como go-playground/validator se necessário.

Se quiser, gero também exemplos de requests curl ou adicionar PATCH/transactional semantics.

## COMMIT (Gerado pelo GPT-4o-mini)
feat: implementa nova API REST para gerenciamento de produtos com CRUD completo e validações conforme JSON Schema.

---
**Modelos da Pipeline:**
- Passo 1: GPT-3.5-turbo
- Passo 2: GPT-5-mini
- Passo 3: GPT-4o-mini  

