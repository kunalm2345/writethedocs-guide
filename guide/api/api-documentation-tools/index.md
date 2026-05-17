---
url: https://www.writethedocs.org/guide/api/api-documentation-tools/
scraped_via: context.dev /web/scrape/markdown
---

# API documentation tools[¶](https://www.writethedocs.org/#api-documentation-tools 'Link to this heading')

Specialized descriptive languages help when writing API documentation. Some of our favorite descriptive languages include:

- [API Blueprint](https://www.writethedocs.org/#blueprint)
 
- Swagger
 

When specifying a descriptive language for your API, you’ll also need tools to create engaging documents. Several tools work best with our favorite descriptive languages:

- [Apiary](https://www.writethedocs.org/#apiary-overview)
 
- Aglio
 
- [Sphinx](https://www.writethedocs.org/../../tools/sphinx/)
 

## Apiary[¶](https://www.writethedocs.org/#apiary 'Link to this heading')

Apiary is a service that allows you to edit and host documentation online.

### Hosting Apiary docs[¶](https://www.writethedocs.org/#hosting-apiary-docs 'Link to this heading')

Apiary provides a service for creating and hosting API documentation described in the [API Blueprint](https://www.writethedocs.org/#blueprint) or Swagger format. Once the API description is complete, Apiary generates interactive documentation in a three column layout. Example requests and responses are shown for every endpoint in multiple programming languages. It also enables the user to make requests to your live API.

### Building Apiary docs[¶](https://www.writethedocs.org/#building-apiary-docs 'Link to this heading')

To build Apiary docs locally, follow these steps:

1. [Install the Apiary CLI Tools.](https://help.apiary.io/tools/apiary-cli/)
 
2. Navigate to the directory containing your `.apib` file.
 
3. Run the following to validate your `.apib` file and create the HTML file:
 
 apiary preview \--path\="myfile.apib" \--output\="myfile.html"
 
4. View the document in your browser.
 

## API Blueprint[¶](https://www.writethedocs.org/#api-blueprint 'Link to this heading')

API Blueprint is a high-level language for describing web APIs. The goal of the API Blueprint format is to support the design-first philosophy for REST APIs; however, the format also works for documenting existing APIs. The files are saved with a .apib extension.

The syntax combines Markdown syntax and Markdown Syntax for Object Notation (MSON). Markdown is a lightweight text formatting syntax and [MSON](https://github.com/apiaryio/mson) is an extension of Markdown for describing data objects.

### Getting started with API Blueprint[¶](https://www.writethedocs.org/#getting-started-with-api-blueprint 'Link to this heading')

The quickest way to get started with API Blueprint is to use [Apiary](https://apiary.io/) to edit and view your documentation by following these steps:

1. Sign up for an account [on Apiary.](https://login.apiary.io/register)
 
2. Follow the [API Blueprint Tutorial.](https://apiblueprint.org/documentation/tutorial.html) to describe an API.
 

### Writing API Blueprint docs[¶](https://www.writethedocs.org/#writing-api-blueprint-docs 'Link to this heading')

The structure for an `.apib` file is:

Metadata
API Name
Resource Group
 Resource
 Action
 Action
 Resource
Resource Group
Data Structures

`Metadata`:

describes the API Blueprint version

`API Name`:

your API name

`Resource Groups`:

describes a collection of related API endpoints

`Resources`:

describes a specific API endpoint

`Actions`:

describes specific HTTP verb actions to an endpoint

`Data Structures`:

describes data used in your API requests/responses. By defining them in a separate section, they can easily be reused.

### Building API Blueprint docs[¶](https://www.writethedocs.org/#building-api-blueprint-docs 'Link to this heading')

The two most popular tools for generating documents from API Blueprints are [Apiary](https://www.writethedocs.org/#apiary-building-docs) and [Aglio](https://github.com/danielgtaylor/aglio).

## Testing API docs[¶](https://www.writethedocs.org/#testing-api-docs 'Link to this heading')

When specifying an API in a descriptive language, you don’t have to manually validate your documents. Tools like Dredd can test your documentation against the live API.