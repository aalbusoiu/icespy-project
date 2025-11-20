///
/// Copyright © 2023 ThingsBoard, Inc.
///

import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SharedModule } from '@shared/public-api';
import { RestSaltComponent } from './rest-salt.component';

@NgModule({
  declarations: [
    RestSaltComponent
  ],
  imports: [
    CommonModule,
    SharedModule,
  ],
  exports: [
    RestSaltComponent
  ]
})
export class RestSaltModule {
}
